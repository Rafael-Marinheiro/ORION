"""11.2 -- Tratamento de Decisões Não Informadas.

O 11.2 impõe TRÊS coisas ao grupo que não informou decisões até o prazo:

  1. "Todas as variáveis decisórias do grupo (produção, compras, vendas,
     investimentos, preços etc.) são mantidas nos mesmos valores da rodada
     anterior."
  2. "O grupo assumirá todos os custos da rodada normalmente."
  3. "o grupo será multado em 10% sobre o valor disponível em caixa ao final
     da rodada anterior."

Até 07/12/2026 o fechamento aplicava a multa (3) e cobrava a folha (2), mas
não repetia nada (1): a equipe que sumia simplesmente não produzia, não
comprava e não vendia. O efeito era o inverso do que o 11.2 pretende --
sumir virava economia. Numa turma de oito equipes semeada aqui, a que perdeu
uma rodada de propósito terminou em PRIMEIRO, com o maior caixa: deixou de
gastar ~R$ 600 mil em insumos e pagou R$ 98 mil de multa.

Este módulo faz o item 1.

INTERPRETAÇÃO -- precisa de ratificação do Dr. Pio
O 11.2 lista "investimentos" entre as variáveis mantidas. Repetir um
investimento ao pé da letra compraria as mesmas máquinas de novo a cada
rodada omitida, e o parque cresceria justamente para quem não joga. Aqui
repetem-se as variáveis de OPERAÇÃO da rodada -- produção, compra de
insumos, expedição e preço --, não as aquisições de capital (investimentos,
projetos da fábrica, treinamento, armazenagem). Nenhuma dessas é um "valor
mantido": são compras de uma vez só.
"""

from decimal import Decimal

from django.db import transaction

from ..models import CompraMateriaPrima, Distribuicao, Producao
from ..services.logistica import calcular_frete_materia_prima
from ..services.operacao_piloto import _debitar_compra
from ..services.penalidade_service import registrou_decisao
from ..services.suprimentos import limite_de_compra


def rodada_base(grupo, rodada: int):
    """A rodada mais recente, antes desta, em que o grupo decidiu algo.

    Não é `rodada - 1`: se a equipe sumiu em duas rodadas seguidas, a
    anterior também foi uma cópia, e copiar a cópia dá no mesmo. Vale a
    última rodada com decisão de verdade.
    """
    for anterior in range(rodada - 1, 0, -1):
        if registrou_decisao(grupo, anterior):
            return anterior
    return None


@transaction.atomic
def repetir_decisoes(grupo, rodada: int) -> dict:
    """Copia para `rodada` as variáveis de operação da última rodada decidida.

    Devolve o que foi copiado, para o fechamento registrar no histórico.
    Idempotente: se a rodada já tem linhas, não duplica.
    """
    base = rodada_base(grupo, rodada)
    if base is None:
        # Nunca decidiu nada. Não há valor anterior a manter, e o 11.2 não
        # inventa um: resta a multa, que o fechamento aplica à parte.
        return {"base": None, "producao": 0, "compras": 0, "envios": 0, "sem_caixa": 0}

    copiados = {"base": base, "producao": 0, "compras": 0, "envios": 0, "sem_caixa": 0}

    if not Producao.objects.filter(grupo=grupo, rodada=rodada).exists():
        for ordem in Producao.objects.filter(
            grupo=grupo, rodada=base, quantidade_planejada__gt=0
        ):
            Producao.objects.create(
                grupo=grupo, produto=ordem.produto, rodada=rodada,
                quantidade_planejada=ordem.quantidade_planejada,
            )
            copiados["producao"] += 1

    # A expedição carrega o preço, que o 11.2 nomeia entre as variáveis
    # mantidas. O frete é apurado no fechamento, como em qualquer envio.
    if not Distribuicao.objects.filter(grupo=grupo, rodada=rodada).exists():
        for envio in Distribuicao.objects.filter(
            grupo=grupo, rodada=base, quantidade__gt=0
        ):
            Distribuicao.objects.create(
                grupo=grupo, produto=envio.produto, cidade=envio.cidade,
                rodada=rodada, quantidade=envio.quantidade,
                preco_unitario=envio.preco_unitario,
                estoque_local=envio.estoque_local,
                # `custo_transporte` nao tem default e e NOT NULL. Zero e o
                # valor certo aqui: o frete deste envio e apurado por
                # `executar_expedicao` no fechamento, como em qualquer outro.
                custo_transporte=Decimal("0"),
            )
            copiados["envios"] += 1

    if not CompraMateriaPrima.objects.filter(grupo=grupo, rodada_pedido=rodada).exists():
        copiados.update(_repetir_compras(grupo, rodada, base))

    return copiados


def _repetir_compras(grupo, rodada: int, base: int) -> dict:
    """Refaz os pedidos de insumo da rodada base, aos preços de hoje.

    O frete é recalculado: distância é a mesma, mas o desconto de retorno do
    7.2.1 depende do que a equipe expediu NESTA rodada, e a capacidade pode
    ter mudado. Copiar o valor antigo gravaria um frete que não corresponde
    a viagem nenhuma.
    """
    from ..services.infraestrutura import capacidade_frete_kg
    from ..services.logistica import peso_produtos_remetidos

    feitas = 0
    sem_caixa = 0
    for pedido in CompraMateriaPrima.objects.filter(
        grupo=grupo, rodada_pedido=base, quantidade_kg__gt=0
    ).select_related("materia_prima", "cidade_fornecedora"):
        # RN-05 continua valendo para a cópia: o teto é 150% do consumo
        # estimado, e a capacidade da fábrica pode ter mudado desde a base.
        limite = limite_de_compra(grupo, pedido.materia_prima, rodada)
        quantidade = min(pedido.quantidade_kg, limite["restante"])
        if quantidade <= 0:
            continue

        preco = pedido.materia_prima.preco_unitario
        frete = calcular_frete_materia_prima(
            distancia_km=pedido.cidade_fornecedora.distancia_km,
            quantidade_kg=quantidade,
            peso_remetido_kg=peso_produtos_remetidos(
                grupo, pedido.cidade_fornecedora, rodada
            ),
            capacidade_kg=capacidade_frete_kg(grupo, rodada),
        )
        total = quantidade * preco + frete["custo"]

        # INTERPRETAÇÃO: o 11.2 não trata de insolvência. Uma equipe sem
        # caixa para repetir a compra não pode ficar com caixa negativo por
        # uma decisão que não tomou, então o pedido que não cabe é
        # descartado -- e contado, para aparecer no histórico da rodada.
        if grupo.capital < total:
            sem_caixa += 1
            continue

        compra = CompraMateriaPrima.objects.create(
            grupo=grupo, materia_prima=pedido.materia_prima,
            cidade_fornecedora=pedido.cidade_fornecedora,
            rodada_pedido=rodada, rodada_recebimento=rodada + 1,
            quantidade_kg=quantidade, preco_unitario=preco,
            custo_logistico=frete["custo"],
            desconto_logistico=frete["desconto_retorno"],
            valor_total=Decimal(total),
        )
        _debitar_compra(grupo, rodada, compra.valor_total)
        feitas += 1

    return {"compras": feitas, "sem_caixa": sem_caixa}
