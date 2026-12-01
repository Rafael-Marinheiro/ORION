from collections import defaultdict
from decimal import Decimal

from django.db.models import Count, Sum

from app.forms import DistribuicaoForm
from app.models import (
    ConsolidadoRodadaGrupo, DemandaCidadeProduto, Distribuicao, Jogo,
    PesquisaMercado, Rodada, SatisfacaoRodadaGrupo,
)
from app.services.eventos import efeito_absoluto, eventos_da_rodada, fator_percentual
from app.services.mercado_publico import guia_de_distribuicao


def serie_armazenagem(grupo, ate):
    saldo = Decimal("0")
    serie = []
    for linha in grupo.consolidados_rodada.filter(rodada__lte=ate).order_by("rodada"):
        aquisicao = linha.custo_aquisicao_armazenagem
        manutencao = linha.custo_manutencao_armazenagem
        economia = linha.economia_armazenagem
        saldo += economia - aquisicao - manutencao
        if aquisicao or manutencao or economia:
            serie.append({"rodada": linha.rodada, "saldo": saldo})
    maior_valor = max((abs(ponto["saldo"]) for ponto in serie), default=Decimal("0"))
    if maior_valor:
        for ponto in serie:
            ponto["largura"] = round(abs(ponto["saldo"]) / maior_valor * 50)
    return serie


def _cobertura_mercado(pesquisas, rodada, mapa):
    registros = {}
    for pesquisa in pesquisas:
        for codigo, faixa in pesquisa.relatorio.get("produtos", {}).items():
            registros[(pesquisa.cidade_id, codigo)] = faixa
    limites = {
        (linha.cidade_id, linha.produto.codigo): linha.demanda_maxima
        for linha in DemandaCidadeProduto.objects.filter(cidade_id__in=mapa).select_related("produto")
    }
    eventos = eventos_da_rodada(rodada.numero, jogo_id=rodada.jogo_id)
    dentro = amostra = 0
    for (praca, codigo), faixa in registros.items():
        if praca not in mapa:
            continue
        amostra += 1
        base = limites.get((praca, codigo), mapa[praca]["demanda"])
        demanda = max(0, int(
            base * fator_percentual(eventos, "demanda", praca)
            + efeito_absoluto(eventos, "demanda", praca)
        ))
        dentro += faixa["minimo"] <= demanda <= faixa["maximo"]
    return {"dentro": dentro, "amostra": amostra}


def painel_piloto_docente(jogo_id, numero):
    jogo = Jogo.objects.select_related("config").filter(pk=jogo_id).first() if jogo_id else None
    if not jogo:
        return None
    config = jogo.config
    if not (config.pesquisa_mercado or config.pessoas or config.infraestrutura):
        return None

    rodadas = list(Rodada.objects.filter(jogo=jogo, fechada=True).order_by("numero"))
    atual = next((r for r in rodadas if r.numero == numero), rodadas[-1] if rodadas else None)
    praca_por_id = {p["id"]: p for p in guia_de_distribuicao(DistribuicaoForm())["cidades"]}
    for praca in praca_por_id.values():
        if praca["rotulo"]:
            x, y, compacto = praca["rotulo"]
            praca.update(x=round(x / 680 * 100, 2), y=round(y / 480 * 100, 2), compacto=compacto)
    dados = {
        "jogo": jogo, "rodadas": rodadas, "rodada": atual, "pracas": list(praca_por_id.values()),
        "pesquisa": config.pesquisa_mercado, "pessoas": config.pessoas, "infraestrutura": config.infraestrutura,
    }
    if not atual:
        return dados

    consolidados = list(ConsolidadoRodadaGrupo.objects.filter(
        grupo__jogo=jogo, rodada=atual.numero,
    ).select_related("grupo").order_by("grupo__nome"))
    escala_resultado = max((abs(item.lucro_rodada) for item in consolidados), default=Decimal("0"))
    periodos = [r.pk for r in rodadas if r.numero <= atual.numero]
    pesquisas = PesquisaMercado.objects.filter(grupo__jogo=jogo, rodada_id__in=periodos)
    contagem = dict(pesquisas.order_by().values("rodada_id").annotate(total=Count("id")).values_list("rodada_id", "total"))
    compradas = list(pesquisas.filter(rodada=atual))
    estudos_praca = defaultdict(int)
    for estudo in compradas:
        estudos_praca[estudo.cidade_id] += 1
    vendas = dict(Distribuicao.objects.filter(
        grupo__jogo=jogo, rodada=atual.numero, processada=True,
    ).order_by().values("cidade_id").annotate(total=Sum("quantidade_vendida")).values_list("cidade_id", "total"))
    for praca in praca_por_id.values():
        praca["quantidade_pesquisas"] = estudos_praca[praca["id"]]
        praca["quantidade_vendida"] = vendas.get(praca["id"], 0)
    satisfacao = dict(SatisfacaoRodadaGrupo.objects.filter(
        grupo__jogo=jogo, rodada=atual.numero,
    ).values_list("grupo_id", "indice_final"))
    dados.update(
        historico_pesquisas=[{"rodada": r.numero, "total": contagem.get(r.pk, 0)} for r in rodadas if r.pk in periodos],
        max_pesquisas=max(contagem.values(), default=1),
        total_pesquisas=len(compradas),
        gasto_medio=sum((estudo.valor for estudo in compradas), Decimal("0")) / max(1, jogo.grupos.count()),
        cobertura=_cobertura_mercado(compradas, atual, praca_por_id),
        equipes=[
            {
                "resumo": resumo,
                "satisfacao": satisfacao.get(resumo.grupo_id),
                "barra_resultado": round(abs(resumo.lucro_rodada) * 50 / escala_resultado) if escala_resultado else 0,
            }
            for resumo in consolidados
        ],
    )
    return dados
