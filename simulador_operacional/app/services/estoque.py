"""Movimentacao de estoque de materia-prima e de produto acabado.

Vivia solta em `views.py`. Saiu para ca porque o fechamento passou a
precisar das mesmas operacoes: o 11.3.b poe producao e distribuicao entre
as acoes executadas no fechamento, e o 13.7 descreve a producao terminando
em "transferencia dos produtos para o estoque de acabados".
"""

from decimal import Decimal

from django.db.models import Sum

from ..models import ComposicaoProduto, EstoqueMateriaPrima, EstoqueProduto


def atualizar_estoque_total_grupo(grupo):
    total = (
        EstoqueProduto.objects.filter(grupo=grupo)
        .aggregate(total=Sum("quantidade"))
        .get("total")
        or 0
    )
    grupo.estoque = int(total)
    grupo.save(update_fields=["estoque"])


def adicionar_estoque_produto(grupo, produto, rodada_numero, quantidade):
    lote, _ = EstoqueProduto.objects.get_or_create(
        grupo=grupo,
        produto=produto,
        rodada_entrada=rodada_numero,
        defaults={"quantidade": 0},
    )
    lote.quantidade += int(quantidade)
    lote.save(update_fields=["quantidade"])
    atualizar_estoque_total_grupo(grupo)


def estoque_disponivel_produto(grupo, produto):
    return int(
        EstoqueProduto.objects.filter(grupo=grupo, produto=produto, quantidade__gt=0)
        .aggregate(total=Sum("quantidade"))
        .get("total")
        or 0
    )


def consumir_estoque_produto(grupo, produto, quantidade):
    """Baixa o acabado em ordem de entrada e devolve as retiradas por lote."""
    quantidade_restante = int(quantidade)
    lotes = EstoqueProduto.objects.filter(
        grupo=grupo,
        produto=produto,
        quantidade__gt=0,
    ).order_by("rodada_entrada", "id")
    disponivel = lotes.aggregate(total=Sum("quantidade")).get("total") or 0
    if disponivel < quantidade_restante:
        return []

    retiradas = []
    for lote in lotes:
        if quantidade_restante <= 0:
            break
        retirada = min(lote.quantidade, quantidade_restante)
        retiradas.append([lote.rodada_entrada, retirada])
        lote.quantidade -= retirada
        lote.save(update_fields=["quantidade"])
        quantidade_restante -= retirada

    atualizar_estoque_total_grupo(grupo)
    return retiradas


def fator_dosagem(grupo, produto, rodada):
    """Quanto do insumo da composicao a linha realmente retira do estoque.

    REGRA NOVA, DE RAFAEL (07/12/2026), pendente de ratificacao: o sistema de
    dosagem inteligente reduz em 5% o consumo de insumos da linha escolhida.

    O fator entra no CONSUMO, nunca na `ComposicaoProduto`. A composicao
    tambem define o peso do produto para o frete (`services/logistica.py`):
    mexer nela faria a dosagem baratear o transporte de produto acabado, o
    que o catalogo nao promete.

    Sem rodada nao ha como saber quais projetos estao ativos, e a consulta de
    tela que so quer saber se "da" nao precisa do desconto: devolve 1.
    """
    if rodada is None:
        return Decimal("1")
    from .melhorias_fabrica import REDUCAO_DOSAGEM, Setor, projetos_novos_ativos

    projeto = projetos_novos_ativos(grupo, rodada).get(Setor.DOSAGEM)
    if projeto and projeto.linha_id == produto.pk:
        return Decimal("1") - REDUCAO_DOSAGEM
    return Decimal("1")


def consumir_materia_prima_para_producao(
    grupo, produto, quantidade_planejada, aplicar_consumo=True, rodada=None, medicoes=None,
):
    from .melhorias_fabrica import Setor, ganho

    fator = fator_dosagem(grupo, produto, rodada)
    composicoes = list(
        ComposicaoProduto.objects.filter(produto=produto).select_related("materia_prima")
    )
    if not composicoes:
        return False, "Produto sem composicao cadastrada."

    faltas = []
    consumos = []

    for item in composicoes:
        cheia = item.quantidade_por_unidade * Decimal(quantidade_planejada)
        necessidade = cheia * fator
        if medicoes is not None and fator < 1:
            ganho(medicoes, Setor.DOSAGEM, "kg de insumo economizados", cheia - necessidade)
        estoque, _ = EstoqueMateriaPrima.objects.get_or_create(
            grupo=grupo,
            materia_prima=item.materia_prima,
            defaults={"quantidade_kg": Decimal("0")},
        )
        if estoque.quantidade_kg < necessidade:
            faltas.append(
                f"{item.materia_prima}: precisa {necessidade} kg, saldo {estoque.quantidade_kg} kg"
            )
        consumos.append((estoque, necessidade))

    if faltas:
        return False, "Materia-prima insuficiente: " + "; ".join(faltas)

    if aplicar_consumo:
        for estoque, necessidade in consumos:
            estoque.quantidade_kg -= necessidade
            estoque.save(update_fields=["quantidade_kg"])

    return True, None


def maximo_produzivel_por_insumo(grupo, produto, rodada=None):
    """Quantas unidades o estoque de MP sustenta (13.7, 13.11).

    O 13.11 manda produzir parcialmente quando falta insumo, entao o que
    importa nao e "da ou nao da", e sim quanto da: o limite e a menor razao
    entre saldo e necessidade, sobre todas as MPs da composicao.
    """
    composicoes = list(
        ComposicaoProduto.objects.filter(produto=produto).select_related("materia_prima")
    )
    if not composicoes:
        return 0

    # O mesmo fator do consumo. Se so o consumo descontasse, o teto diria
    # "cabem 100" e o consumo gastaria insumo de 95: a linha produziria menos
    # do que o estoque sustenta, e o aluno veria "matéria-prima" como
    # limitador em uma rodada que tinha material sobrando.
    fator = fator_dosagem(grupo, produto, rodada)
    saldos = {
        estoque.materia_prima_id: estoque.quantidade_kg
        for estoque in EstoqueMateriaPrima.objects.filter(grupo=grupo)
    }
    limites = []
    for item in composicoes:
        por_unidade = item.quantidade_por_unidade * fator
        if por_unidade <= 0:
            continue
        saldo = saldos.get(item.materia_prima_id, Decimal("0"))
        limites.append(int(saldo // por_unidade))
    return min(limites) if limites else 0
