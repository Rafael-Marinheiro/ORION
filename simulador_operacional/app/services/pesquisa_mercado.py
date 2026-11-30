"""Projeção de mercado do piloto e compra privada por equipe."""

from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.db.models import Count, F, Sum

from app.forms import DistribuicaoForm
from app.models import (
    Decisao,
    DemandaCidadeProduto,
    Distribuicao,
    EventoRodada,
    GameConfig,
    Grupo,
    PesquisaMercado,
    Rodada,
)
from app.services.eventos import efeito_absoluto, fator_percentual


PRODUTOS_PESQUISA = ("A", "B", "C")
MINIMO_EQUIPES_HISTORICO = 3
FATOR_LIMITE_INFERIOR = Decimal("0.80")


def _configuracao(grupo):
    if grupo.jogo_id:
        return grupo.jogo.config
    return GameConfig.objects.filter(pk=1).first()


def _historico_publicado(rodada, cidade):
    anteriores = Rodada.objects.filter(
        jogo_id=rodada.jogo_id, fechada=True, numero__lt=rodada.numero
    ).values("numero")
    resultados = (
        Distribuicao.objects.filter(
            grupo__jogo_id=rodada.jogo_id,
            rodada__in=anteriores,
            cidade=cidade,
            produto__codigo__in=PRODUTOS_PESQUISA,
            quantidade_vendida__gt=0,
            processada=True,
        )
        .values("produto__codigo", "rodada")
        .annotate(
            equipes=Count("grupo", distinct=True),
            unidades=Sum("quantidade_vendida"),
            receita=Sum("receita_realizada"),
        )
        .filter(equipes__gte=MINIMO_EQUIPES_HISTORICO)
        .order_by("-rodada", "produto__codigo")
    )
    historico = {}
    for linha in resultados:
        codigo = linha["produto__codigo"]
        if codigo not in historico:
            historico[codigo] = {
                "rodada": linha["rodada"],
                "unidades_vendidas": linha["unidades"],
                "preco_medio": f'{linha["receita"] / linha["unidades"]:.2f}',
            }
    return historico


def projetar_mercado(rodada, cidade):
    """Usa os tetos, o boletim da rodada e vendas de rodadas já fechadas."""
    historico = _historico_publicado(rodada, cidade)
    boletim = (
        EventoRodada.objects.filter(
            rodada=rodada.numero, jogo_id=rodada.jogo_id, evento__tipo="demanda"
        )
        .select_related("evento")
        .prefetch_related("evento__cidades")
        .order_by("manual", "pk")
    )
    eventos = []
    for registro in boletim:
        cidades = list(registro.evento.cidades.all())
        if not cidades or cidade in cidades:
            eventos.append(registro.evento)

    multiplicador = fator_percentual(eventos, "demanda", cidade.pk)
    ajuste = efeito_absoluto(eventos, "demanda", cidade.pk)
    tetos = dict(
        DemandaCidadeProduto.objects.filter(cidade=cidade).values_list(
            "produto__codigo", "demanda_maxima"
        )
    )

    produtos = {}
    for codigo in PRODUTOS_PESQUISA:
        referencia = historico.get(codigo)
        teto_ajustado = max(0, int(tetos.get(codigo, cidade.demanda) * multiplicador + ajuste))
        sinal = teto_ajustado if referencia is None else referencia["unidades_vendidas"]
        minimo = int(min(teto_ajustado, sinal) * FATOR_LIMITE_INFERIOR)
        produtos[codigo] = {
            "minimo": minimo,
            "maximo": teto_ajustado,
            "historico": referencia,
        }
    return {
        "produtos": produtos,
        "eventos": [evento.frase_indicativa or evento.nome for evento in eventos],
    }


def contexto_pesquisa_mercado(grupo, rodada, *, pode_editar=False):
    if not grupo or not rodada or rodada.jogo_id != grupo.jogo_id:
        return {}
    configuracao = _configuracao(grupo)
    compras = list(
        PesquisaMercado.objects.filter(grupo=grupo, rodada=rodada)
        .select_related("cidade", "rodada")
        .order_by("cidade__nome")
    )
    habilitada = bool(configuracao and configuracao.pesquisa_mercado)
    return {
        "pesquisa_habilitada": habilitada or bool(compras),
        "pesquisa_pode_comprar": habilitada and pode_editar,
        "pesquisa_preco": configuracao.preco_pesquisa_mercado if habilitada else None,
        "pesquisa_rodada_pk": rodada.pk,
        "pesquisas_rodada": compras,
    }


@transaction.atomic
def comprar_pesquisa(grupo, rodada_id, cidade_id, usuario):
    from app.views import obter_ceo_rodada, obter_rodada_ativa

    rodadas = Rodada.objects.filter(pk=rodada_id, jogo_id=grupo.jogo_id)
    # Em SQLite, reserve a escrita antes da primeira leitura. Dois POSTs
    # simultâneos poderiam ler sem compra e disputar a promoção das travas.
    if connection.vendor == "sqlite":
        rodadas.update(fechada=F("fechada"))
    # O fechamento toma a trava da rodada antes de atualizar o caixa.
    rodada = rodadas.select_for_update().first()
    if rodada is None:
        raise ValidationError("Rodada indisponível para a equipe.")
    grupo = Grupo.objects.select_for_update().get(pk=grupo.pk)
    if grupo.jogo_id != rodada.jogo_id:
        raise ValidationError("Rodada indisponível para a equipe.")
    if not grupo.membros.filter(pk=usuario.pk, status_usuario=True).exists():
        raise PermissionDenied
    if obter_ceo_rodada(grupo, rodada.numero) != usuario:
        raise PermissionDenied("Apenas o CEO da rodada pode contratar a pesquisa.")

    existente = PesquisaMercado.objects.filter(grupo=grupo, rodada=rodada, cidade_id=cidade_id).first()
    if existente:
        return existente, False

    if obter_rodada_ativa(grupo) != rodada:
        raise ValidationError("A pesquisa pode ser contratada durante a rodada ativa.")
    if Decisao.objects.filter(grupo=grupo, rodada=rodada.numero).exists():
        raise ValidationError("A equipe já submeteu as decisões desta rodada.")
    configuracao = _configuracao(grupo)
    if not configuracao or not configuracao.pesquisa_mercado:
        raise ValidationError("A pesquisa de mercado está desabilitada nesta turma.")
    valor = configuracao.preco_pesquisa_mercado
    if valor <= 0:
        raise ValidationError("Preço da pesquisa indisponível.")
    cidade = DistribuicaoForm.base_fields["cidade"].queryset.filter(pk=cidade_id).first()
    if cidade is None:
        raise ValidationError("Selecione uma praça ativa.")
    if grupo.capital < valor:
        raise ValidationError("Saldo insuficiente para contratar a pesquisa de mercado.")

    # Com a rodada travada, todas as equipes recebem o mesmo relatório da praça.
    relatorio = (
        PesquisaMercado.objects.filter(rodada=rodada, cidade=cidade)
        .order_by("pk")
        .values_list("relatorio", flat=True)
        .first()
    )
    if relatorio is None:
        relatorio = projetar_mercado(rodada, cidade)

    # A condição no UPDATE também protege o saldo quando o banco não aplica FOR UPDATE.
    debitou = Grupo.objects.filter(pk=grupo.pk, capital__gte=valor).update(capital=F("capital") - valor)
    if not debitou:
        raise ValidationError("Saldo insuficiente para contratar a pesquisa de mercado.")
    compra = PesquisaMercado.objects.create(
        grupo=grupo, rodada=rodada, cidade=cidade, valor=valor, relatorio=relatorio
    )
    return compra, True
