from decimal import Decimal

from ..models import Cidade, Distribuicao, MarketShareCidadeProduto


def distribuir_demanda(rodada: int) -> None:
    """Distribui a demanda das cidades entre os grupos na rodada."""
    for cidade in Cidade.objects.all():
        envios = list(
            Distribuicao.objects.filter(cidade=cidade, rodada=rodada).select_related("grupo", "produto")
        )
        if not envios:
            continue

        envios.sort(key=lambda e: Decimal(e.preco_unitario))

        demanda_restante = cidade.limite_demanda if cidade.limite_demanda > 0 else cidade.demanda
        for envio in envios:
            if demanda_restante <= 0:
                vendas = 0
            else:
                vendas = min(envio.quantidade, demanda_restante)

            envio.quantidade_vendida = vendas
            envio.quantidade_sobra = max(envio.quantidade - vendas, 0)
            envio.receita_realizada = (Decimal(vendas) * envio.preco_unitario).quantize(Decimal("0.01"))
            envio.processada = True
            envio.save(
                update_fields=[
                    "quantidade_vendida",
                    "quantidade_sobra",
                    "receita_realizada",
                    "processada",
                ]
            )

            if envio.produto_id:
                MarketShareCidadeProduto.objects.update_or_create(
                    grupo=envio.grupo,
                    cidade=cidade,
                    produto=envio.produto,
                    rodada=rodada,
                    defaults={"quantidade_vendida": vendas, "market_share_percent": Decimal("0")},
                )

            demanda_restante -= vendas


def executar_expedicao(*, grupo, rodada, evento=None, eventos=None, medicoes=None):
    """Baixa o acabado e cobra o frete -- no fechamento, nao na submissao.

    O 11.3.b lista "Producao, vendas, compras, distribuicao" entre as acoes
    executadas no fechamento, nessa ordem: a expedicao acontece DEPOIS da
    producao, senao a equipe nao conseguiria enviar o que produziu na mesma
    rodada. Que e a mesma rodada, o 6.2 prova ao falar do produto B --
    "perde validade apos 1 rodada; unidades nao comercializadas ate o
    encerramento da rodada sao descartadas". Se o B so pudesse ser enviado
    na rodada seguinte, seria invendavel por construcao.

    Envio sem estoque suficiente sai parcial, pelo mesmo principio do 13.11,
    e o 13.10 so admite "a venda de produtos validos e disponiveis".

    Devolve (custo_do_frete, ajustes) -- o RN-05 pede alerta ao CEO.
    """
    from collections import defaultdict
    from decimal import ROUND_DOWN

    from .estoque import consumir_estoque_produto, estoque_disponivel_produto
    from .infraestrutura import capacidade_frete_kg
    from .logistica import calcular_frete, peso_do_envio
    from .melhorias_fabrica import ECONOMIA_DOCA_VIAGEM, Setor, ganho, projetos_novos_ativos
    from .eventos import efeito_absoluto, fator_percentual, lista_de_eventos

    ativos = lista_de_eventos(eventos, evento)

    custo_total = Decimal("0")
    ajustes = []
    capacidade_kg = capacidade_frete_kg(grupo, rodada)
    projetos = projetos_novos_ativos(grupo, rodada)
    consolidar = Setor.CONSOLIDACAO in projetos
    docas = Setor.DOCAS in projetos
    rotas = defaultdict(list)

    envios = Distribuicao.objects.filter(
        grupo=grupo, rodada=rodada, expedida=False, produto__isnull=False
    ).select_related("produto", "cidade")

    for envio in envios:
        pedido = int(envio.quantidade)
        disponivel = estoque_disponivel_produto(grupo, envio.produto)
        enviado = min(pedido, disponivel)

        if enviado < pedido:
            ajustes.append(
                {"produto": envio.produto, "cidade": envio.cidade,
                 "pedido": pedido, "enviado": enviado}
            )

        if enviado > 0:
            retiradas = consumir_estoque_produto(
                grupo=grupo, produto=envio.produto, quantidade=enviado
            )
            if envio.produto.perecivel:
                envio.lotes_pereciveis = retiradas
            chave = (envio.cidade_id, None if consolidar else envio.pk)
            rotas[chave].append((envio, peso_do_envio(envio.produto, enviado)))

        envio.quantidade = enviado
        envio.custo_transporte = Decimal("0")
        envio.expedida = True
        envio.save(update_fields=["quantidade", "custo_transporte", "expedida", "lotes_pereciveis"])

    for (cidade_id, _), lotes in rotas.items():
        distancia = lotes[0][0].cidade.distancia_km
        peso_total = sum(peso for _, peso in lotes)
        normal = calcular_frete(distancia, peso_total, capacidade_kg=capacidade_kg)
        fator = fator_percentual(ativos, "custo_transporte", cidade_id)
        acrescimo = efeito_absoluto(ativos, "custo_transporte", cidade_id)

        if consolidar and len(lotes) > 1:
            separadas = [calcular_frete(distancia, peso, capacidade_kg=capacidade_kg) for _, peso in lotes]
            ganho(medicoes, Setor.CONSOLIDACAO, "viagens evitadas",
                  sum(frete["viagens"] for frete in separadas) - normal["viagens"])
            ganho(medicoes, Setor.CONSOLIDACAO, "R$ de frete evitado",
                  (sum(frete["custo"] for frete in separadas) - normal["custo"]) * fator
                  + (len(lotes) - 1) * acrescimo)

        custo = normal["custo"] * fator + acrescimo
        if docas:
            desconto = normal["viagens"] * ECONOMIA_DOCA_VIAGEM * fator if distancia > 0 else Decimal("0")
            custo -= desconto
            ganho(medicoes, Setor.DOCAS, "R$ de frete evitado", desconto)

        custo = custo.quantize(Decimal("0.01"))
        restante = custo
        for indice, (envio, peso) in enumerate(lotes):
            if indice == len(lotes) - 1:
                parte = restante
            elif peso_total > 0:
                parte = (custo * peso / peso_total).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
            else:
                parte = Decimal("0")
            envio.custo_transporte = parte
            envio.save(update_fields=["custo_transporte"])
            restante -= parte
        custo_total += custo

    return custo_total, ajustes
