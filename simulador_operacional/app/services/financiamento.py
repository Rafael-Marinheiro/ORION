"""Emprestimo compulsorio para caixa negativo.

REGRA NOVA, DE RAFAEL (07/12/2026). NAO ESTA NA DOCUMENTACAO DO DR. PIO e
depende de ratificacao. O que a documentacao traz e o vizinho dela:

  * RN-09 (5): "saldo negativo (fluxo de caixa negativo) por duas rodadas
    consecutivas implica na restricao de investimento". Continua valendo --
    ver `caixa_negativo_consecutivo` em services/investimentos.py, que conta
    a rodada do emprestimo como negativa mesmo depois de o emprestimo
    reequilibrar o caixa. Sem isso, o emprestimo apagaria o RN-09.
  * 11.3.d: "pagamentos e recebimentos relacionados a financiamentos",
    citado na sequencia do fechamento sem nunca ser definido. E aqui que
    estas parcelas entram.

O ENUNCIADO
A equipe que fecha a rodada com caixa negativo toma um emprestimo que cobre
exatamente o rombo. Em uma parcela, os juros sao 3,5% por rodada; cada
rodada a mais de parcelamento acrescenta 0,1 ponto percentual por rodada,
ate 5,0%.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from ..modelos_operacao import Financiamento
from ..parametros import (
    JUROS_FINANCIAMENTO_BASE,
    JUROS_FINANCIAMENTO_POR_PARCELA_EXTRA,
    JUROS_FINANCIAMENTO_TETO,
)

CENTAVOS = Decimal("0.01")


def taxa_para(parcelas: int) -> Decimal:
    """Juros por rodada de um emprestimo dividido em `parcelas` rodadas."""
    if parcelas < 1:
        raise ValidationError("O parcelamento comeca em uma rodada.")
    taxa = JUROS_FINANCIAMENTO_BASE + JUROS_FINANCIAMENTO_POR_PARCELA_EXTRA * (parcelas - 1)
    return min(taxa, JUROS_FINANCIAMENTO_TETO)


def parcelas_maximas(grupo, rodada: int) -> int:
    """Ate onde da para parcelar sem passar do fim do jogo.

    Parcelar alem da ultima rodada deixaria divida sem cobranca, e a equipe
    que tomasse o maior emprestimo na penultima rodada sairia sem pagar.
    """
    total = 15
    if grupo.jogo_id and grupo.jogo.config_id:
        total = grupo.jogo.config.numero_rodadas
    # O teto de juros e atingido em 16 parcelas; alem disso o parcelamento
    # nao muda nada alem de adiar.
    return max(1, min(16, total - rodada + 1))


def opcoes_de_parcelamento(grupo, rodada: int, principal: Decimal) -> list[dict]:
    """O que a tela mostra: para cada divisao possivel, taxa e parcela."""
    opcoes = []
    for n in range(1, parcelas_maximas(grupo, rodada) + 1):
        taxa = taxa_para(n)
        amortizacao = (principal / n).quantize(CENTAVOS)
        opcoes.append({
            "parcelas": n,
            "taxa": taxa,
            "taxa_percentual": (taxa * 100).quantize(Decimal("0.1")),
            "primeira_parcela": amortizacao + (principal * taxa).quantize(CENTAVOS),
            "custo_total_juros": custo_total_de_juros(principal, n),
        })
    return opcoes


def custo_total_de_juros(principal: Decimal, parcelas: int) -> Decimal:
    """Soma dos juros de toda a vida do emprestimo, com amortizacao constante.

    Serve para a tela poder dizer quanto o parcelamento mais longo custa de
    verdade -- a parcela cai e o total sobe, e as duas coisas precisam estar
    na mesma tela para a decisao ser informada.
    """
    taxa = taxa_para(parcelas)
    amortizacao = (principal / parcelas).quantize(CENTAVOS)
    saldo = principal
    total = Decimal("0")
    for n in range(parcelas):
        total += (saldo * taxa).quantize(CENTAVOS)
        saldo = Decimal("0") if n == parcelas - 1 else saldo - amortizacao
    return total.quantize(CENTAVOS)


@transaction.atomic
def contratar_compulsorio(grupo, rodada: int, deficit: Decimal) -> Financiamento | None:
    """Cobre um caixa negativo e devolve o emprestimo criado.

    `deficit` e o valor POSITIVO que falta. Nasce em uma parcela, a taxa mais
    baixa: a equipe nao escolheu tomar o emprestimo, entao nao pode ser posta
    na taxa mais cara sem decidir. Reparcelar e escolha dela, na tela.
    """
    deficit = Decimal(deficit).quantize(CENTAVOS)
    if deficit <= 0:
        return None
    existente = Financiamento.objects.filter(
        grupo=grupo, rodada_contratacao=rodada
    ).first()
    if existente:
        # Fechar a mesma rodada duas vezes nao pode emprestar duas vezes.
        return existente

    emprestimo = Financiamento.objects.create(
        grupo=grupo, rodada_contratacao=rodada, valor_principal=deficit,
        parcelas=1, taxa_rodada=taxa_para(1), saldo_devedor=deficit,
    )
    grupo.capital += deficit
    grupo.save(update_fields=["capital"])
    return emprestimo


@transaction.atomic
def reparcelar(emprestimo: Financiamento, parcelas: int) -> Financiamento:
    """Troca o numero de parcelas enquanto nenhuma foi cobrada.

    Depois da primeira cobranca a taxa ja produziu efeito no caixa e no DRE
    de uma rodada fechada; mudar a taxa ali reescreveria um resultado
    publicado.
    """
    if emprestimo.quitado:
        raise ValidationError("O financiamento ja foi quitado.")
    if emprestimo.parcelas_pagas:
        raise ValidationError(
            "O parcelamento so pode mudar antes da primeira parcela: a taxa "
            "ja entrou no resultado de uma rodada fechada."
        )
    teto = parcelas_maximas(emprestimo.grupo, emprestimo.rodada_contratacao)
    if not 1 <= parcelas <= teto:
        raise ValidationError(
            f"O parcelamento vai de 1 a {teto} rodadas -- o que resta do ciclo."
        )
    emprestimo.parcelas = parcelas
    emprestimo.taxa_rodada = taxa_para(parcelas)
    emprestimo.save(update_fields=["parcelas", "taxa_rodada"])
    return emprestimo


@transaction.atomic
def cobrar_parcelas(grupo, rodada: int) -> dict:
    """Cobra a parcela da rodada de todos os emprestimos ativos do grupo.

    Nao debita o caixa: devolve o valor para o fechamento somar aos custos da
    rodada, junto com a folha e o frete. Debitar aqui faria o mesmo dinheiro
    sair duas vezes, uma no service e outra no `custos_extras`.
    """
    total_juros = Decimal("0")
    total_amortizacao = Decimal("0")
    cobrados = []
    emprestimos = Financiamento.objects.select_for_update().filter(
        grupo=grupo, quitado=False, rodada_contratacao__lt=rodada
    )
    for emprestimo in emprestimos:
        juros = emprestimo.juros_da_proxima
        amortizacao = emprestimo.amortizacao
        emprestimo.saldo_devedor -= amortizacao
        emprestimo.parcelas_pagas += 1
        emprestimo.juros_pagos += juros
        if emprestimo.parcelas_pagas >= emprestimo.parcelas or emprestimo.saldo_devedor <= 0:
            emprestimo.saldo_devedor = Decimal("0")
            emprestimo.quitado = True
            emprestimo.rodada_quitacao = rodada
        emprestimo.save(update_fields=[
            "saldo_devedor", "parcelas_pagas", "juros_pagos", "quitado", "rodada_quitacao",
        ])
        total_juros += juros
        total_amortizacao += amortizacao
        cobrados.append(emprestimo)

    return {
        "juros": total_juros.quantize(CENTAVOS),
        "amortizacao": total_amortizacao.quantize(CENTAVOS),
        "total": (total_juros + total_amortizacao).quantize(CENTAVOS),
        "emprestimos": cobrados,
    }


def contexto_financiamento(grupo, rodada: int) -> dict:
    """O que a tela precisa saber."""
    ativos = list(
        Financiamento.objects.filter(grupo=grupo, quitado=False).order_by("rodada_contratacao")
    )
    quitados = list(
        Financiamento.objects.filter(grupo=grupo, quitado=True).order_by("rodada_contratacao")
    )
    # So o emprestimo que ainda nao teve parcela cobrada pode ser reparcelado.
    reparcelaveis = [e for e in ativos if not e.parcelas_pagas]
    return {
        "financiamentos_ativos": ativos,
        "financiamentos_quitados": quitados,
        "divida_total": sum((e.saldo_devedor for e in ativos), Decimal("0")),
        "proxima_cobranca": sum(
            (e.proxima_parcela for e in ativos if e.rodada_contratacao < rodada), Decimal("0")
        ),
        "juros_ja_pagos": sum(
            (e.juros_pagos for e in ativos + quitados), Decimal("0")
        ),
        "reparcelaveis": [
            {
                "emprestimo": e,
                "opcoes": opcoes_de_parcelamento(grupo, e.rodada_contratacao, e.valor_principal),
            }
            for e in reparcelaveis
        ],
    }
