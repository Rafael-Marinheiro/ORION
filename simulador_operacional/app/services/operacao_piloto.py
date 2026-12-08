from copy import copy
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
    Investimento,
    Producao,
    ResultadoFinanceiro,
    Rodada,
)
from app.parametros import CUSTO_ARMAZENAGEM_PERCENT, OPERADORES_POR_MAQUINA
from app.services.estoque_praca import estoque_na_praca
from app.services.investimentos import impedimento_para_investir
from app.services.melhorias_fabrica import (
    CARGA_VALORIZACAO, CUSTO_TREINAMENTO_CAPACITADO, DESCONTO_ARMAZENAGEM_REGIONAL,
    GANHO_TROCA, MAQUINAS_CELULA, MELHORIAS, PONTOS_CENTRO, PONTOS_VALORIZACAO,
    PROTECAO_ERGONOMIA, PROTECAO_FALHA, Setor, afeta_linha, ganho,
    operadores_da_reserva, projetos_novos_ativos,
)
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


def custo_treinamento(grupo, rodada):
    """Quanto a equipe paga pelo treinamento desta rodada.

    REGRA NOVA, DE RAFAEL (07/12/2026), pendente de ratificacao: o centro de
    capacitacao tecnica baixa o treinamento de R$ 12.000 para R$ 9.000,
    mantendo os 5 pontos de satisfacao. O centro de treinamento antigo
    (`centro_treino`) continua como era, somando 2 pontos sem mexer no preco:
    sao dois projetos diferentes, e uma turma em andamento que comprou o
    antigo nao muda de regra no meio do jogo.
    """
    if rodada is None:
        return CUSTO_TREINAMENTO
    if Setor.CAPACITACAO in projetos_novos_ativos(grupo, rodada):
        return CUSTO_TREINAMENTO_CAPACITADO
    return CUSTO_TREINAMENTO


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
    custo = custo_treinamento(grupo, rodada.numero)
    _debitar_compra(grupo, rodada.numero, custo)
    return TreinamentoRodadaGrupo.objects.create(
        grupo=grupo, rodada=rodada.numero, custo=custo, contratado_por=usuario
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
def contratar_projeto_setorial(*, grupo, rodada, usuario, setor, linha_id=None, praca_id=None):
    grupo, rodada = _validar_compra(grupo, rodada, usuario, "infraestrutura")
    ficha = MELHORIAS.get(setor)
    custo = ficha.custo if ficha else CUSTOS_PROJETOS.get(setor)
    if custo is None:
        raise ValidationError("Projeto de infraestrutura inválido.")
    if grupo.projetos_setoriais.filter(setor=setor).exists():
        raise ValidationError("A equipe já contratou este projeto.")

    linha = None
    praca = None
    investimento = None
    if ficha:
        if rodada.numero >= grupo.jogo.config.numero_rodadas:
            raise ValidationError("O projeto precisa de uma rodada posterior para entrar em operação.")
        if ficha.modulo_extra and not getattr(grupo.jogo.config, ficha.modulo_extra):
            raise ValidationError("O módulo associado a este projeto está desativado.")
        if ficha.precisa_linha:
            from app.services.producao import garantir_capacidades_grupo

            garantir_capacidades_grupo(grupo)
            try:
                capacidade = grupo.capacidades_produto.select_related("produto").get(
                    produto_id=int(linha_id), produto__ativo=True,
                )
            except (TypeError, ValueError, CapacidadeProdutoGrupo.DoesNotExist):
                raise ValidationError("Selecione uma linha de produção habilitada.") from None
            codigos = {codigo.strip() for codigo in grupo.jogo.config.produtos_habilitados.split(",") if codigo.strip()}
            if codigos and capacidade.produto.codigo not in codigos:
                raise ValidationError("A linha de produção está desabilitada nesta turma.")
            linha = capacidade.produto
        if ficha.precisa_praca:
            from app.models import Cidade

            try:
                praca = Cidade.objects.get(pk=int(praca_id))
            except (TypeError, ValueError, Cidade.DoesNotExist):
                raise ValidationError("Selecione uma praça de destino.") from None

        celula = setor == ProjetoSetorialGrupo.Setor.CELULA
        ordem = Investimento(
            grupo=grupo, rodada=rodada.numero, rodada_ativacao=rodada.numero + 1,
            categoria="maquinas" if celula else "projeto", produto=linha,
            quantidade=MAQUINAS_CELULA if celula else 1, valor=custo,
        )
        impedimento = impedimento_para_investir(grupo, ordem)
        if impedimento:
            raise ValidationError(impedimento)
        if celula:
            investimento = ordem
            investimento.save()

    _debitar_compra(grupo, rodada.numero, custo)
    return ProjetoSetorialGrupo.objects.create(
        grupo=grupo, setor=setor, linha=linha, praca=praca, investimento_maquinas=investimento,
        rodada_aquisicao=rodada.numero, custo_aquisicao=custo, contratado_por=usuario,
    )


def satisfacao_anterior(grupo, rodada):
    anterior = (
        SatisfacaoRodadaGrupo.objects.filter(grupo=grupo, rodada__lt=rodada)
        .order_by("-rodada")
        .values_list("indice_final", flat=True)
        .first()
    )
    return SATISFACAO_INICIAL if anterior is None else anterior


# Faixas do clima. REGRA NOVA, DE RAFAEL (08/12/2026), pendente de
# ratificacao do Dr. Pio: a satisfacao passa a ter os dois sentidos. Ate
# aqui ela so sabia punir -- abaixo de 70 a capacidade caia, e acima disso
# nada acontecia -- e o afastamento vinha so de evento, sem olhar para o
# clima. Ver o item 12-A de docs/RATIFICACOES_PENDENTES.md.
#
#   indice  | capacidade | afastamento do clima
#   ------- | ---------- | --------------------
#      100  |   +10%     |   0%
#       70  |     --     |   0%   <- ponto neutro
#       40  |   -10%     |   0%   <- piso da perda, inicio das faltas
#        0  |   -10%     |  20%
SATISFACAO_NEUTRA = Decimal("70")
SATISFACAO_CRITICA = Decimal("40")
VARIACAO_CAPACIDADE = Decimal("0.10")
AFASTAMENTO_CLIMA_MAX = Decimal("20")
# Quanto do afastamento de evento a equipe satisfeita absorve: na
# satisfacao cheia, metade de quem faltaria por causa do evento aparece.
ALIVIO_AFASTAMENTO_MAX = Decimal("0.50")


def _faixa(indice, de, para):
    """Quanto o indice andou de `de` ate `para`, de 0 a 1."""
    return max(ZERO, min(UM, (Decimal(indice) - de) / (para - de)))


def fator_capacidade_satisfacao(indice):
    """Multiplicador dos minutos nominais pelo clima da rodada anterior.

    Simetrico em torno de 70: cai ate -10% na satisfacao critica e sobe ate
    +10% na satisfacao cheia. Equipe desmotivada rende menos; equipe
    satisfeita rende mais.
    """
    indice = Decimal(indice)
    if indice >= SATISFACAO_NEUTRA:
        return UM + VARIACAO_CAPACIDADE * _faixa(indice, SATISFACAO_NEUTRA, Decimal("100"))
    return UM - VARIACAO_CAPACIDADE * _faixa(indice, SATISFACAO_NEUTRA, SATISFACAO_CRITICA)


def afastamento_por_clima(indice):
    """Parcela da equipe, em %, que falta por desmotivacao.

    Zero enquanto o indice estiver em 40 ou acima: faltar ao servico nao e
    reacao a qualquer queda de humor, e sim ao clima ja deteriorado. Dali
    para baixo cresce em linha reta ate 20% com o indice zerado.
    """
    return (AFASTAMENTO_CLIMA_MAX * _faixa(indice, SATISFACAO_CRITICA, ZERO)).quantize(CENTAVOS)


def _fracao_com_clima(fracao_de_eventos, indice):
    """Parcela da equipe em servico, com evento e clima na mesma conta.

    O afastamento de evento e o do clima se somam -- uma greve nao cancela
    a desmotivacao --, e a satisfacao acima de 70 desconta parte do
    afastamento de evento: quem gosta do lugar volta antes.
    """
    afastados_evento = (UM - Decimal(str(fracao_de_eventos))) * 100
    alivio = ALIVIO_AFASTAMENTO_MAX * _faixa(indice, SATISFACAO_NEUTRA, Decimal("100"))
    afastados = afastados_evento * (UM - alivio) + afastamento_por_clima(indice)
    return max(ZERO, UM - min(Decimal("100"), afastados) / 100)


def fracao_de_operadores_no_posto(grupo, rodada, *, impactos=None):
    """Quem aparece para trabalhar na rodada: evento mais clima.

    Entra no lugar de `fracao_de_operadores`, que so enxerga evento. Com o
    modulo de pessoas desligado o clima nao existe e a conta e a antiga.
    """
    from app.services.eventos import fracao_de_operadores

    fracao = fracao_de_operadores(grupo, rodada, impactos=impactos)
    if not modulo_habilitado(grupo, "pessoas"):
        return fracao
    return _fracao_com_clima(fracao, satisfacao_anterior(grupo, rodada))


def linha_com_expansoes_programadas(linha, rodada):
    pendentes = linha.grupo.investimentos.filter(
        produto_id=linha.produto_id, categoria__in=("maquinas", "rh"),
        processado=False, rodada_ativacao__lte=rodada,
    ).values_list("categoria", "quantidade")
    projetada = copy(linha)
    for categoria, quantidade in pendentes:
        if categoria == "maquinas":
            projetada.maquinas += quantidade
        else:
            projetada.operadores += quantidade
    return projetada


def minutos_nominais(linha, fracao_operadores, reserva=0):
    operadores_disponiveis = int(linha.operadores * fracao_operadores) + reserva
    maquinas_ativas = min(linha.maquinas, operadores_disponiveis // OPERADORES_POR_MAQUINA)
    return maquinas_ativas * linha.minutos_por_maquina


def capacidade_linha_na_rodada(
    linha, rodada, fracao_operadores=1.0, *, fator=None, projetos=None, reserva=0,
    eventos=(), medicoes=None,
):
    tempo_producao = linha.produto.tempo_producao_min
    if tempo_producao <= 0:
        return 0
    if fator is None:
        fator = UM
        if modulo_habilitado(linha.grupo, "pessoas"):
            fator = fator_capacidade_satisfacao(satisfacao_anterior(linha.grupo, rodada))
    if projetos is None:
        projetos = projetos_novos_ativos(linha.grupo, rodada)
    nominais = minutos_nominais(linha, fracao_operadores, reserva)
    if reserva:
        ganho(medicoes, Setor.RESERVA, "operadores realocados", reserva)
        ganho(medicoes, Setor.RESERVA, "min recuperados", nominais - minutos_nominais(linha, fracao_operadores))

    if afeta_linha(projetos, Setor.CELULA, linha):
        celula = projetos[Setor.CELULA].investimento_maquinas
        if celula and celula.processado:
            base_sem_celula = min(
                linha.maquinas - MAQUINAS_CELULA,
                (int(linha.operadores * fracao_operadores) + reserva) // OPERADORES_POR_MAQUINA,
            ) * linha.minutos_por_maquina
            ganho(medicoes, Setor.CELULA, "min nominais disponíveis", nominais - base_sem_celula)

    fator_processo = fator_automacao(linha.grupo, rodada)
    if afeta_linha(projetos, Setor.TROCA_RAPIDA, linha):
        fator_processo += GANHO_TROCA
        ganho(medicoes, Setor.TROCA_RAPIDA, "min equivalentes disponíveis", nominais * GANHO_TROCA)
    minutos = nominais * fator_processo * fator
    perda = max((abs(ev.impacto_percentual) for ev in eventos
                 if ev.modo_aplicacao == "estado" and ev.efeito_estado == "falha_parcial"), default=0)
    perda = min(perda, 100) / Decimal("100")
    if perda and afeta_linha(projetos, Setor.MANUTENCAO, linha):
        ganho(medicoes, Setor.MANUTENCAO, "min recuperados", minutos * perda * PROTECAO_FALHA)
        perda *= UM - PROTECAO_FALHA
    return int(minutos * (UM - perda) // tempo_producao)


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
    projetos = projetos_novos_ativos(grupo, rodada)
    ordens = list(ordens)
    reserva = operadores_da_reserva(projetos, linhas, ordens, fracao_operadores)
    carga = ZERO
    automacao = fator_automacao(grupo, rodada)
    for ordem in ordens:
        if somente_linhas_operadas and ordem.quantidade_produzida == 0:
            continue
        linha = linhas.get(ordem.produto_id)
        if linha is None or ordem.produto.tempo_producao_min <= 0:
            continue
        fator = automacao + (GANHO_TROCA if afeta_linha(projetos, Setor.TROCA_RAPIDA, linha) else ZERO)
        nominais = minutos_nominais(linha, fracao_operadores, reserva.get(ordem.produto_id, 0)) * fator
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


def _variacao_satisfacao(
    indice_anterior, carga, treinamento, projetos=None, medicoes=None,
    *, ajuste_eventos=ZERO, afastamento=ZERO,
):
    projetos = projetos or {}
    ajuste_carga = pontos_por_carga(carga).quantize(CENTAVOS)
    ajuste_treinamento = PONTOS_TREINAMENTO if treinamento else 0
    limite = lambda indice: max(ZERO, min(Decimal("100"), indice))
    indice_base = indice_anterior + ajuste_carga + ajuste_treinamento + ajuste_eventos
    if Setor.ERGONOMIA in projetos and ajuste_carga < 0:
        recuperados = min(PROTECAO_ERGONOMIA, -ajuste_carga)
        ajuste_carga += recuperados
        ganho(medicoes, Setor.ERGONOMIA, "pontos de satisfação", limite(indice_base + recuperados) - limite(indice_base))
        indice_base += recuperados
    if treinamento and Setor.TREINAMENTO in projetos:
        ajuste_treinamento += PONTOS_CENTRO
        ganho(medicoes, Setor.TREINAMENTO, "pontos de satisfação", limite(indice_base + PONTOS_CENTRO) - limite(indice_base))
        indice_base += PONTOS_CENTRO
    # REGRA NOVA, DE RAFAEL (07/12/2026), pendente de ratificacao: o programa
    # de valorizacao profissional soma 2 pontos quando houve producao efetiva
    # e a carga ficou entre 65% e 80%.
    #
    # "Producao efetiva" nao precisa de teste proprio no fechamento: a carga
    # que chega aqui vem de `carga_planejada(..., somente_linhas_operadas=True)`,
    # que ignora as linhas que produziram zero. Carga de 65% ja prova que a
    # fabrica rodou. Na projecao da tela a carga e a planejada, como deve ser:
    # ali o numero e previsao, nao apuracao.
    ajuste_valorizacao = 0
    piso, teto = CARGA_VALORIZACAO
    if Setor.VALORIZACAO in projetos and piso <= carga <= teto:
        ajuste_valorizacao = PONTOS_VALORIZACAO
        ganho(medicoes, Setor.VALORIZACAO, "pontos de satisfação", limite(indice_base + PONTOS_VALORIZACAO) - limite(indice_base))
    indice_final = (
        indice_anterior + ajuste_carga + ajuste_treinamento
        + ajuste_valorizacao + ajuste_eventos
    )
    limitado = max(ZERO, min(Decimal("100"), indice_final))
    return {
        "indice_anterior": indice_anterior,
        "carga": carga.quantize(Decimal("0.000001")),
        "ajuste_carga": ajuste_carga,
        "ajuste_treinamento": ajuste_treinamento,
        "ajuste_valorizacao": ajuste_valorizacao,
        "ajuste_eventos": ajuste_eventos,
        "afastamento_percentual": afastamento,
        "indice_final": limitado,
        # A carga vai de 0 a 1; a tela fala em %. Converter aqui e nao no
        # template porque o `floatformat` do Django nao faz porcentagem.
        "carga_percent": (carga * 100).quantize(CENTAVOS),
        # Quanto a trava de 0-100 comeu da soma das parcelas. Sem isto a
        # tela mostra parcelas que nao fecham com o total e o aluno fica
        # sem saber se a conta esta errada ou se bateu no teto.
        "pontos_no_limite": (indice_final - limitado).quantize(CENTAVOS),
    }


# Geometria do grafico de pontos da satisfacao. Calculada aqui e nao no
# template porque a linguagem de template do Django nao faz aritmetica, e
# nao em JavaScript porque a pagina e renderizada no servidor e o grafico
# precisa existir para quem le com leitor de tela ou imprime.
#
# O SVG carrega so o desenho -- grade, linha e pontos. Todo texto (os
# numeros do eixo, o rotulo de cada rodada e a dica que aparece no ponto)
# e HTML posicionado em cima dele, pelos percentuais que esta funcao
# devolve. Dentro do SVG o texto encolhe junto com o desenho: a 254px de
# largura, que e o que o cartao da, uma fonte de 7 unidades virava 5,5px.
GRAFICO = {
    "largura": 320, "altura": 100,
    "x0": 6, "x1": 314,
    "y_teto": 6, "y_piso": 94,
}
# Os numeros do eixo. De 25 em 25 em vez do 0/70/100 anterior, que dava
# tres marcas mal distribuidas e nao deixava estimar valor nenhum.
ESCALA_SATISFACAO = (100, 75, 50, 25, 0)


def _y_satisfacao(valor):
    """Converte um indice de 0 a 100 na coordenada vertical do desenho."""
    teto, piso = Decimal(GRAFICO["y_teto"]), Decimal(GRAFICO["y_piso"])
    valor = max(ZERO, min(Decimal("100"), Decimal(valor)))
    return (piso - (valor / 100) * (piso - teto)).quantize(Decimal("0.01"))


def _percent(valor, total):
    return (Decimal(valor) * 100 / Decimal(total)).quantize(CENTAVOS)


def _topo_percent(indice):
    return _percent(_y_satisfacao(indice), GRAFICO["altura"])


def serie_satisfacao(historico, projecao=None):
    """Pontos do grafico: um por rodada fechada, mais a projecao em aberto.

    Devolve None quando nao ha nada para desenhar. Um ponto so nao vira
    grafico -- uma trajetoria de um ponto nao e trajetoria --, mas ainda
    assim sai desenhado, porque a alternativa e a tela mudar de forma
    entre a primeira e a segunda rodada.
    """
    valores = [(ponto, Decimal(ponto.indice_final), False) for ponto in historico]
    if projecao:
        valores.append((None, Decimal(projecao["indice_final"]), True))
    if not valores:
        return None

    x0, x1 = Decimal(GRAFICO["x0"]), Decimal(GRAFICO["x1"])
    passo = (x1 - x0) / (len(valores) - 1) if len(valores) > 1 else ZERO
    pontos = []
    for i, (origem, valor, e_projecao) in enumerate(valores):
        x = (x0 + passo * i) if len(valores) > 1 else (x0 + x1) / 2
        y = _y_satisfacao(valor)
        pontos.append({
            "rodada": None if e_projecao else origem.rodada,
            "valor": valor,
            "x": x.quantize(CENTAVOS),
            "y": y,
            "projecao": e_projecao,
            # Para o HTML que fica por cima do desenho.
            "esquerda_percent": _percent(x, GRAFICO["largura"]),
            "topo_percent": _percent(y, GRAFICO["altura"]),
            # As parcelas da rodada, que saiam numa lista abaixo do grafico
            # e agora aparecem na dica do proprio ponto.
            "detalhe": None if e_projecao else origem,
        })

    fechados = [p for p in pontos if not p["projecao"]]
    return {
        **GRAFICO,
        "pontos": pontos,
        # `polyline` so liga as rodadas fechadas: o trecho ate a projecao e
        # tracejado, porque projecao nao e resultado.
        "linha": " ".join(f'{p["x"]},{p["y"]}' for p in fechados),
        "tracejado": (
            f'{fechados[-1]["x"]},{fechados[-1]["y"]} {pontos[-1]["x"]},{pontos[-1]["y"]}'
            if projecao and fechados else ""
        ),
        "escala": [
            {"valor": v, "y": _y_satisfacao(v), "topo_percent": _topo_percent(v)}
            for v in ESCALA_SATISFACAO
        ],
    }


def efeito_da_satisfacao(indice):
    """O que o indice de hoje faz com a fabrica da rodada que vem.

    A tela dizia so "capacidade disponivel de X%", que e o efeito sem a
    causa e nao menciona a presenca.
    """
    capacidade = ((fator_capacidade_satisfacao(indice) - UM) * 100).quantize(CENTAVOS)
    return {
        "indice": Decimal(indice),
        "capacidade_percent": capacidade,
        "afastamento_percent": afastamento_por_clima(indice),
        "alivio_percent": (
            ALIVIO_AFASTAMENTO_MAX * _faixa(indice, SATISFACAO_NEUTRA, Decimal("100")) * 100
        ).quantize(CENTAVOS),
    }


def apurar_satisfacao(grupo, rodada, *, eventos, fracao_operadores, medicoes=None, impactos=()):
    if not modulo_habilitado(grupo, "pessoas"):
        return
    carga = ZERO
    if not producao_bloqueada(eventos):
        carga = carga_planejada(grupo, rodada, fracao_operadores, somente_linhas_operadas=True)
    apuracao = _variacao_satisfacao(
        satisfacao_anterior(grupo, rodada),
        carga,
        TreinamentoRodadaGrupo.objects.filter(grupo=grupo, rodada=rodada).exists(),
        projetos_novos_ativos(grupo, rodada), medicoes,
        ajuste_eventos=sum((efeito["satisfacao"] for efeito in impactos), ZERO),
        afastamento=(100 * (UM - Decimal(str(fracao_operadores)))).quantize(CENTAVOS),
    )
    # `_variacao_satisfacao` devolve tambem valores derivados para a tela
    # (`carga_percent`, `pontos_no_limite`), que nao sao campos do modelo.
    # Filtrar pelos campos concretos em vez de montar duas estruturas: assim
    # um campo novo no modelo passa a ser gravado sem mexer aqui.
    campos = {f.name for f in SatisfacaoRodadaGrupo._meta.concrete_fields}
    SatisfacaoRodadaGrupo.objects.update_or_create(
        grupo=grupo,
        rodada=rodada,
        defaults={k: v for k, v in apuracao.items() if k in campos},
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


def custo_armazenagem_produtos(grupo, capacidade_kg=ARMAZEM_AMPLIADO_KG):
    valor_estoque = ZERO
    valor_elegivel = ZERO
    for lote, _, unidades_internas in lotes_armazenagem(grupo, capacidade_kg):
        custo_unitario = lote.produto.custo_unitario_estimado
        valor_estoque += lote.quantidade * custo_unitario
        if lote.produto.codigo in PRODUTOS_ELEGIVEIS:
            valor_elegivel += unidades_internas * custo_unitario
    for lote in estoque_na_praca(grupo).filter(produto__perecivel=False):
        valor_estoque += Decimal(lote.quantidade) * lote.produto.custo_unitario_estimado
    taxa = CUSTO_ARMAZENAGEM_PERCENT / Decimal("100")
    return valor_estoque * taxa, valor_elegivel * taxa


def taxa_armazenagem_da_praca(grupo, rodada):
    """Taxa de 2% sobre o estoque elegivel parado na praca do centro regional.

    O estoque de praca paga a taxa cheia em `custo_armazenagem_produtos`: ele
    entra em `valor_estoque` e nunca em `valor_elegivel`, que conta so posicoes
    internas da fabrica. Entao o desconto regional precisa da sua propria base.
    """
    projeto = projetos_novos_ativos(grupo, rodada).get(Setor.ARMAZENAGEM_REGIONAL)
    if not projeto or not projeto.praca_id:
        return ZERO
    valor = sum(
        (
            Decimal(lote.quantidade) * lote.produto.custo_unitario_estimado
            for lote in estoque_na_praca(grupo).filter(
                produto__perecivel=False,
                produto__codigo__in=PRODUTOS_ELEGIVEIS,
                cidade_id=projeto.praca_id,
            )
        ),
        ZERO,
    )
    return valor * CUSTO_ARMAZENAGEM_PERCENT / Decimal("100")


def efeitos_armazenagem(grupo, rodada, taxa_elegivel, medicoes=None):
    manutencao, economia = ZERO, ZERO
    if not modulo_habilitado(grupo, "infraestrutura"):
        return manutencao, economia
    if InfraestruturaArmazenagemGrupo.objects.filter(
        grupo=grupo, rodada_aquisicao__lt=rodada
    ).exists():
        manutencao = CUSTO_MANUTENCAO_ARMAZENAGEM
        economia = (taxa_elegivel * DESCONTO_ARMAZENAGEM).quantize(CENTAVOS)
    # REGRA NOVA, DE RAFAEL (07/12/2026), pendente de ratificacao: o centro de
    # armazenagem regional desconta 25% da taxa (2% -> 1,5%) sobre o estoque
    # elegivel de uma praca. Nao depende do armazem ampliado: sao coisas
    # diferentes, uma dentro da fabrica e outra na praca.
    regional = (
        taxa_armazenagem_da_praca(grupo, rodada) * DESCONTO_ARMAZENAGEM_REGIONAL
    ).quantize(CENTAVOS)
    if regional:
        ganho(medicoes, Setor.ARMAZENAGEM_REGIONAL, "R$ de armazenagem evitada", regional)
        economia += regional
    return manutencao, economia


def contexto_operacao(*, grupo, rodada):
    from app.services.eventos import impactos_na_equipe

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
        impactos = impactos_na_equipe(grupo, rodada.numero) if rodada else []
        if rodada:
            if rodada.fechada and ultimo and ultimo.rodada == rodada.numero:
                indice_capacidade = ultimo.indice_anterior
            if not rodada.fechada:
                fracao = fracao_de_operadores_no_posto(grupo, rodada.numero, impactos=impactos)
                projecao = _variacao_satisfacao(
                    indice, carga_planejada(grupo, rodada.numero, fracao), treinamento,
                    projetos_novos_ativos(grupo, rodada.numero),
                    ajuste_eventos=sum((efeito["satisfacao"] for efeito in impactos), ZERO),
                    afastamento=(100 * (UM - Decimal(str(fracao)))).quantize(CENTAVOS),
                )
        contexto.update(
            satisfacao_atual=indice,
            fator_capacidade=fator_capacidade_satisfacao(indice_capacidade),
            efeito_satisfacao=efeito_da_satisfacao(indice_capacidade),
            historico_satisfacao=historico,
            projecao_satisfacao=projecao,
            grafico_satisfacao=serie_satisfacao(historico, projecao),
            impactos_na_equipe=impactos,
            treinamento=treinamento,
            custo_treinamento=custo_treinamento(grupo, rodada.numero if rodada else None),
            # O bonus do treinamento avulso nao e sempre 5: quem tem o centro
            # de treinamento aposentado leva 7. A tela dizia 5 para todo
            # mundo, e para esses times o numero estava errado.
            pontos_treinamento=(
                PONTOS_TREINAMENTO + PONTOS_CENTRO
                if rodada and Setor.TREINAMENTO in projetos_novos_ativos(grupo, rodada.numero)
                else PONTOS_TREINAMENTO
            ),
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
