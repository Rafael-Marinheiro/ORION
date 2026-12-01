"""Saldo de produtos já entregues às praças, conforme o §9.2."""

from collections import defaultdict
from decimal import Decimal

from app.models import Distribuicao

from .perecibilidade import lote_vence_no_fechamento


def estoque_na_praca(grupo):
    return grupo.envios.filter(
        estoque_local=True, processada=False, quantidade__gt=0, produto__isnull=False
    ).select_related("produto")


def registrar_sobras_da_praca(envios, rodada):
    """Mantém o preço da oferta e separa as perdas por vencimento do saldo futuro."""
    perdas = defaultdict(Decimal)
    saldos = []
    for envio in envios:
        quantidade = envio.quantidade_sobra
        if not quantidade:
            continue
        lotes_validos = []
        if envio.produto.perecivel:
            vendidas = envio.quantidade_vendida
            sobras = quantidade
            lotes = envio.lotes_pereciveis or [[rodada, envio.quantidade]]
            for rodada_entrada, volume in lotes:
                vendidos_do_lote = min(volume, vendidas)
                vendidas -= vendidos_do_lote
                restante = min(volume - vendidos_do_lote, sobras)
                if not restante:
                    continue
                sobras -= restante
                if lote_vence_no_fechamento(envio.produto, rodada_entrada, rodada):
                    quantidade -= restante
                    perdas[envio.grupo_id] += restante * envio.produto.custo_unitario_estimado
                else:
                    lotes_validos.append([rodada_entrada, restante])

        if quantidade:
            saldos.append(Distribuicao(
                grupo_id=envio.grupo_id,
                produto_id=envio.produto_id,
                cidade_id=envio.cidade_id,
                rodada=rodada + 1,
                quantidade=quantidade,
                preco_unitario=envio.preco_unitario,
                custo_transporte=Decimal("0"),
                expedida=True,
                estoque_local=True,
                lotes_pereciveis=lotes_validos,
            ))
    Distribuicao.objects.bulk_create(saldos)
    return perdas
