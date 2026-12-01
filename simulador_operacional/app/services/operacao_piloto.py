from decimal import ROUND_CEILING, Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from app.modelos_operacao import (
    InfraestruturaArmazenagemGrupo,
    ProjetoSetorialGrupo,
    SatisfacaoRodadaGrupo,
    TreinamentoRodadaGrupo,
)
from app.models import (
    CapacidadeProdutoGrupo,
    Decisao,
    Grupo,
    Producao,
    ResultadoFinanceiro,
    Rodada,
)
from app.parametros import CUSTO_ARMAZENAGEM_PERCENT, OPERADORES_POR_MAQUINA
from app.services.estoque_praca import estoque_na_praca
from app.services.infraestrutura import (
    ARMAZEM_AMPLIADO_KG,
    CUSTOS_PROJETOS,
    fator_automacao,
    lotes_armazenagem,
)

CENTAVOS = Decimal("0.01")
ZERO = Decimal("0")
UM = Decimal("1")
SATISFACAO_INICIAL = Decimal("72")
CUSTO_TREINAMENTO = Decimal("12000")
PONTOS_TREINAMENTO = 5
CUSTO_AQUISICAO_ARMAZENAGEM = Decimal("24000")
CUSTO_MANUTENCAO_ARMAZENAGEM = Decimal("1000")
DESCONTO_ARMAZENAGEM = Decimal("0.15")
PRODUTOS_ELEGIVEIS = {"A", "C"}


def modulo_habilitado(grupo, modulo):
    return bool(grupo.jogo_id and getattr(grupo.jogo.config, modulo))


def _validar_compra(grupo, rodada, usuario, modulo):
    from app.views import obter_ceo_rodada

    # Mesma ordem de bloqueio do fechamento. A checagem de prazo usa o
    # relógio depois de obter as travas.
    rodada = Rodada.objects.select_for_update().filter(pk=rodada.pk).first()
    grupo = Grupo.objects.select_for_update().get(pk=grupo.pk)
    if rodada is None or rodada.jogo_id != grupo.jogo_id:
        raise ValidationError("A rodada não pertence à turma da equipe.")
    if not modulo_habilitado(grupo, modulo):
        raise ValidationError("Este módulo está desativado para a turma.")
    rodada_ativa = Rodada.objects.filter(
        jogo_id=grupo.jogo_id, fechada=False, fim__gt=timezone.now()
    ).order_by("numero").first()
    if rodada_ativa is None or rodada_ativa.pk != rodada.pk:
        raise ValidationError("Apenas a rodada aberta aceita novas decisões.")
    ceo = obter_ceo_rodada(grupo, rodada.numero)
    if (
        not ceo
        or ceo.pk != usuario.pk
        or not grupo.membros.filter(pk=usuario.pk, status_usuario=True).exists()
    ):
        raise ValidationError("Apenas o CEO da rodada pode registrar a contratação.")
    if Decisao.objects.filter(grupo=grupo, rodada=rodada.numero).exists():
        raise ValidationError("A submissão desta rodada já foi enviada.")
    return grupo, rodada


def _debitar_compra(grupo, rodada, custo):
    if grupo.capital < custo:
        raise ValidationError("Saldo insuficiente para a contratação.")
    grupo.capital -= custo
    grupo.save(update_fields=["capital"])
    resultado, _ = ResultadoFinanceiro.objects.get_or_create(grupo=grupo, rodada=rodada)
    resultado.custos += custo
    resultado.saldo_caixa = grupo.capital
    resultado.lucro = resultado.receita - resultado.custos
    resultado.save(update_fields=["custos", "saldo_caixa", "lucro"])


@transaction.atomic
def comprar_treinamento(*, grupo, rodada, usuario):
    grupo, rodada = _validar_compra(grupo, rodada, usuario, "pessoas")
    if TreinamentoRodadaGrupo.objects.filter(grupo=grupo, rodada=rodada.numero).exists():
        raise ValidationError("A equipe já contratou o treinamento desta rodada.")
    _debitar_compra(grupo, rodada.numero, CUSTO_TREINAMENTO)
    return TreinamentoRodadaGrupo.objects.create(
        grupo=grupo, rodada=rodada.numero, custo=CUSTO_TREINAMENTO, contratado_por=usuario
    )


@transaction.atomic
def contratar_armazenagem(*, grupo, rodada, usuario):
    grupo, rodada = _validar_compra(grupo, rodada, usuario, "infraestrutura")
    if InfraestruturaArmazenagemGrupo.objects.filter(grupo=grupo).exists():
        raise ValidationError("A equipe já contratou a armazenagem eficiente.")
    _debitar_compra(grupo, rodada.numero, CUSTO_AQUISICAO_ARMAZENAGEM)
    return InfraestruturaArmazenagemGrupo.objects.create(
        grupo=grupo,
        rodada_aquisicao=rodada.numero,
        custo_aquisicao=CUSTO_AQUISICAO_ARMAZENAGEM,
        contratado_por=usuario,
    )


@transaction.atomic
def contratar_projeto_setorial(*, grupo, rodada, usuario, setor):
    grupo, rodada = _validar_compra(grupo, rodada, usuario, "infraestrutura")
    custo = CUSTOS_PROJETOS.get(setor)
    if custo is None:
        raise ValidationError("Projeto de infraestrutura inválido.")
    if grupo.projetos_setoriais.filter(setor=setor).exists():
        raise ValidationError("A equipe já contratou a melhoria deste setor.")
    _debitar_compra(grupo, rodada.numero, custo)
    return ProjetoSetorialGrupo.objects.create(
        grupo=grupo, setor=setor, rodada_aquisicao=rodada.numero,
        custo_aquisicao=custo, contratado_por=usuario,
    )


def satisfacao_anterior(grupo, rodada):
    anterior = (
        SatisfacaoRodadaGrupo.objects.filter(grupo=grupo, rodada__lt=rodada)
        .order_by("-rodada")
        .values_list("indice_final", flat=True)
        .first()
    )
    return SATISFACAO_INICIAL if anterior is None else anterior


def fator_capacidade_satisfacao(indice):
    faixa = max(ZERO, min(UM, (Decimal("70") - indice) / Decimal("30")))
    return UM - Decimal("0.10") * faixa


def minutos_nominais(linha, fracao_operadores):
    operadores_disponiveis = int(linha.operadores * fracao_operadores)
    maquinas_ativas = min(linha.maquinas, operadores_disponiveis // OPERADORES_POR_MAQUINA)
    return maquinas_ativas * linha.minutos_por_maquina


def capacidade_linha_na_rodada(linha, rodada, fracao_operadores=1.0, *, fator=None):
    if fator is None:
        fator = UM
        if modulo_habilitado(linha.grupo, "pessoas"):
            fator = fator_capacidade_satisfacao(satisfacao_anterior(linha.grupo, rodada))
    fator *= fator_automacao(linha.grupo, rodada)
    if fator == UM:
        return linha.capacidade_com_operadores(fracao_operadores)
    tempo_producao = linha.produto.tempo_producao_min
    if tempo_producao <= 0:
        return 0
    return int(minutos_nominais(linha, fracao_operadores) * fator // tempo_producao)


def producao_bloqueada(eventos):
    return any(
        evento.modo_aplicacao == "estado" and evento.efeito_estado == "bloqueio_producao"
        for evento in eventos
    )


def carga_planejada(grupo, rodada, fracao_operadores=1.0, *, somente_linhas_operadas=False):
    linhas = {
        linha.produto_id: linha
        for linha in CapacidadeProdutoGrupo.objects.filter(grupo=grupo)
    }
    ordens = Producao.objects.filter(
        grupo=grupo, rodada=rodada, quantidade_planejada__gt=0
    ).select_related("produto")
    if somente_linhas_operadas:
        ordens = ordens.filter(quantidade_produzida__gt=0)
    carga = ZERO
    automacao = fator_automacao(grupo, rodada)
    for ordem in ordens:
        linha = linhas.get(ordem.produto_id)
        if linha is None or ordem.produto.tempo_producao_min <= 0:
            continue
        nominais = minutos_nominais(linha, fracao_operadores) * automacao
        if nominais:
            planejados = Decimal(ordem.quantidade_planejada) * ordem.produto.tempo_producao_min
            carga = max(carga, min(UM, planejados / nominais))
    return carga


def pontos_por_carga(carga):
    if carga <= Decimal("0.50"):
        return ZERO
    if carga < Decimal("0.65"):
        return Decimal("2") * (carga - Decimal("0.50")) / Decimal("0.15")
    if carga <= Decimal("0.80"):
        return Decimal("2")
    if carga <= Decimal("0.85"):
        return Decimal("2") * (Decimal("0.85") - carga) / Decimal("0.05")
    return -Decimal("6") * (carga - Decimal("0.85")) / Decimal("0.15")


def _variacao_satisfacao(indice_anterior, carga, treinamento):
    ajuste_carga = pontos_por_carga(carga).quantize(CENTAVOS)
    ajuste_treinamento = PONTOS_TREINAMENTO if treinamento else 0
    indice_final = indice_anterior + ajuste_carga + ajuste_treinamento
    return {
        "indice_anterior": indice_anterior,
        "carga": carga.quantize(Decimal("0.000001")),
        "ajuste_carga": ajuste_carga,
        "ajuste_treinamento": ajuste_treinamento,
        "indice_final": max(ZERO, min(Decimal("100"), indice_final)),
    }


def apurar_satisfacao(grupo, rodada, *, eventos, fracao_operadores):
    if not modulo_habilitado(grupo, "pessoas"):
        return
    carga = ZERO
    if not producao_bloqueada(eventos):
        carga = carga_planejada(grupo, rodada, fracao_operadores, somente_linhas_operadas=True)
    SatisfacaoRodadaGrupo.objects.update_or_create(
        grupo=grupo,
        rodada=rodada,
        defaults=_variacao_satisfacao(
            satisfacao_anterior(grupo, rodada),
            carga,
            TreinamentoRodadaGrupo.objects.filter(grupo=grupo, rodada=rodada).exists(),
        ),
    )


def custos_contratados(grupo, rodada):
    treinamento = TreinamentoRodadaGrupo.objects.filter(grupo=grupo, rodada=rodada).first()
    projeto = InfraestruturaArmazenagemGrupo.objects.filter(
        grupo=grupo, rodada_aquisicao=rodada
    ).first()
    custos_setoriais = dict(
        grupo.projetos_setoriais.filter(rodada_aquisicao=rodada)
        .values_list("setor", "custo_aquisicao")
    )
    return (
        treinamento.custo if treinamento else ZERO,
        projeto.custo_aquisicao if projeto else ZERO,
        custos_setoriais.get(ProjetoSetorialGrupo.Setor.FRETE, ZERO),
        custos_setoriais.get(ProjetoSetorialGrupo.Setor.PRODUCAO, ZERO),
    )


def custo_armazenagem_produtos(grupo):
    valor_estoque = ZERO
    valor_elegivel = ZERO
    for lote, _, unidades_internas in lotes_armazenagem(grupo, ARMAZEM_AMPLIADO_KG):
        custo_unitario = lote.produto.custo_unitario_estimado
        valor_estoque += lote.quantidade * custo_unitario
        if lote.produto.codigo in PRODUTOS_ELEGIVEIS:
            valor_elegivel += unidades_internas * custo_unitario
    for lote in estoque_na_praca(grupo).filter(produto__perecivel=False):
        valor_estoque += Decimal(lote.quantidade) * lote.produto.custo_unitario_estimado
    taxa = CUSTO_ARMAZENAGEM_PERCENT / Decimal("100")
    return valor_estoque * taxa, valor_elegivel * taxa


def efeitos_armazenagem(grupo, rodada, taxa_elegivel):
    if modulo_habilitado(grupo, "infraestrutura") and (
        InfraestruturaArmazenagemGrupo.objects.filter(
            grupo=grupo, rodada_aquisicao__lt=rodada
        ).exists()
    ):
        economia = (taxa_elegivel * DESCONTO_ARMAZENAGEM).quantize(CENTAVOS)
        return CUSTO_MANUTENCAO_ARMAZENAGEM, economia
    return ZERO, ZERO


def contexto_operacao(*, grupo, rodada):
    pessoas = modulo_habilitado(grupo, "pessoas")
    infraestrutura = modulo_habilitado(grupo, "infraestrutura")
    contexto = {"pessoas": pessoas, "infraestrutura": infraestrutura}
    if pessoas:
        historico = SatisfacaoRodadaGrupo.objects.filter(grupo=grupo).order_by("rodada")
        treinamento = None
        if rodada:
            ultima_rodada = rodada.numero if rodada.fechada else rodada.numero - 1
            historico = historico.filter(rodada__lte=ultima_rodada)
            treinamento = TreinamentoRodadaGrupo.objects.filter(
                grupo=grupo, rodada=rodada.numero
            ).first()
        historico = list(historico)
        ultimo = historico[-1] if historico else None
        indice = ultimo.indice_final if ultimo else SATISFACAO_INICIAL
        indice_capacidade = indice
        projecao = None
        if rodada:
            if rodada.fechada and ultimo and ultimo.rodada == rodada.numero:
                indice_capacidade = ultimo.indice_anterior
            if not rodada.fechada:
                projecao = _variacao_satisfacao(
                    indice, carga_planejada(grupo, rodada.numero), treinamento
                )
        contexto.update(
            satisfacao_atual=indice,
            fator_capacidade=fator_capacidade_satisfacao(indice_capacidade),
            historico_satisfacao=historico,
            projecao_satisfacao=projecao,
            treinamento=treinamento,
            custo_treinamento=CUSTO_TREINAMENTO,
        )
    if infraestrutura:
        projetos = InfraestruturaArmazenagemGrupo.objects.filter(grupo=grupo)
        rodada_numero = rodada.numero if rodada else 0
        if rodada:
            projetos = projetos.filter(rodada_aquisicao__lte=rodada_numero)
        projeto = projetos.first()
        _, elegivel = custo_armazenagem_produtos(grupo)
        economia = (elegivel * DESCONTO_ARMAZENAGEM).quantize(CENTAVOS)
        ganho = economia - CUSTO_MANUTENCAO_ARMAZENAGEM
        custo_aquisicao = projeto.custo_aquisicao if projeto else CUSTO_AQUISICAO_ARMAZENAGEM
        retorno = custo_aquisicao / ganho if ganho > 0 else None
        restantes = grupo.jogo.config.numero_rodadas - rodada_numero
        contexto.update(
            projeto_armazenagem=projeto,
            armazenagem_ativa=bool(projeto and projeto.rodada_ativacao <= rodada_numero),
            custo_aquisicao_armazenagem=custo_aquisicao,
            custo_manutencao_armazenagem=CUSTO_MANUTENCAO_ARMAZENAGEM,
            economia_armazenagem_estimada=economia,
            retorno_armazenagem_rodadas=(
                int(retorno.to_integral_value(rounding=ROUND_CEILING)) if retorno is not None else None
            ),
            prazo_armazenagem_insuficiente=bool(rodada and (retorno is None or restantes < retorno)),
        )
    return contexto
