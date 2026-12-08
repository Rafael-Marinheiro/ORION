from __future__ import annotations

from ..models import LinhaProducao


def registrar_producao(linha: LinhaProducao, quantidade: int) -> None:
    """Registra a produção realizada em uma linha específica."""
    linha.producao += quantidade
    linha.save()


def calcular_eficiencia(linha: LinhaProducao) -> float:
    """Retorna a eficiência da linha de produção."""
    if linha.capacidade == 0:
        return 0.0
    return linha.producao / linha.capacidade


def garantir_capacidades_grupo(grupo):
    """Materializa o parque inicial do grupo, se ainda nao existir.

    13.4 da o parque de largada: 15 maquinas para A, 15 para B e 10 para C,
    cada uma com 400 minutos por rodada, e o 14.3 exige dois operadores por
    maquina. Isto so cria as linhas que faltam -- nunca mexe em quem ja tem.

    Vivia em `views.garantir_capacidades_grupo` e so rodava quando alguem
    abria o painel: um grupo cujo CEO nunca entrou fechava a rodada sem
    fabrica, e o primeiro termo do EO (12.3.1) saia zerado por falta de
    cadastro, nao por ma operacao.
    """
    from ..models import CapacidadeProdutoGrupo, Produto
    from ..parametros import (
        MAQUINAS_INICIAIS_POR_PRODUTO,
        MINUTOS_POR_MAQUINA_RODADA,
        OPERADORES_POR_MAQUINA,
    )

    for produto in Produto.objects.filter(ativo=True):
        maquinas = MAQUINAS_INICIAIS_POR_PRODUTO.get(produto.codigo, 0)
        CapacidadeProdutoGrupo.objects.get_or_create(
            grupo=grupo,
            produto=produto,
            defaults={
                "maquinas": maquinas,
                "operadores": maquinas * OPERADORES_POR_MAQUINA,
                "minutos_por_maquina": MINUTOS_POR_MAQUINA_RODADA,
            },
        )


def executar_producao(*, grupo, rodada, evento=None, eventos=None,
                      fracao_operadores=1.0, medicoes=None):
    """13.7 -- a ordem de producao vira producao, no fechamento da rodada.

    O 11.3.b poe "Producao" entre as acoes executadas no fechamento, e o
    13.12 lista "Quantidade produzida por tipo de produto" entre os
    indicadores GERADOS pela Producao: quantidade produzida e apuracao do
    sistema, nao numero digitado pelo aluno. Por isso o painel registra
    `quantidade_planejada` (a ordem) e quem preenche `quantidade_produzida`
    e esta funcao.

    A sequencia e a do 13.7, na ordem em que ele escreve:

    1. recebimento da ordem de producao por produto;
    2. verificacao da capacidade de tempo por linha (A, B e C separadas,
       como manda o 13.11: "cada produto so pode ser produzido em sua linha");
    3. calculo da quantidade produzivel por tempo disponivel e insumos;
    4. producao parcial, se necessario, limitada pelo tempo ou insumos;
    5. transferencia dos produtos para o estoque de acabados.

    Custo: 13.9 -- "o custo corresponde ao valor das materias-primas
    consumidas" e "o tempo de maquina nao gera custo operacional adicional".
    Cobra-se o que SAIU, nunca o que foi planejado.

    Devolve (custo_total, ajustes), com `ajustes` descrevendo cada linha que
    produziu menos que o pedido -- o RN-05 exige "alerta ao CEO".
    """
    from decimal import Decimal

    from ..models import CapacidadeProdutoGrupo, Producao
    from .estoque import (
        adicionar_estoque_produto,
        consumir_materia_prima_para_producao,
        maximo_produzivel_por_insumo,
    )
    from .eventos import efeito_absoluto, fator_percentual, lista_de_eventos
    from .operacao_piloto import (
        capacidade_linha_na_rodada,
        fator_capacidade_satisfacao,
        modulo_habilitado,
        producao_bloqueada,
        satisfacao_anterior,
    )

    from .melhorias_fabrica import operadores_da_reserva, projetos_novos_ativos

    ativos = lista_de_eventos(eventos, evento)
    projetos = projetos_novos_ativos(grupo, rodada)
    custo_total = Decimal("0")
    ajustes = []

    # `bloqueio_producao` era verificado so no registro da ordem, pela tela.
    # O fechamento produzia assim mesmo o que tivesse sido registrado antes
    # do evento entrar -- efeito pela metade, que e pior que efeito nenhum:
    # a tela diz que a producao esta bloqueada e o resultado mostra producao.
    bloqueada = producao_bloqueada(ativos)
    fator_satisfacao = Decimal("1")
    if modulo_habilitado(grupo, "pessoas"):
        fator_satisfacao = fator_capacidade_satisfacao(satisfacao_anterior(grupo, rodada))

    capacidades = {
        linha.produto_id: linha
        for linha in CapacidadeProdutoGrupo.objects.filter(grupo=grupo)
    }
    ordens = list(Producao.objects.filter(grupo=grupo, rodada=rodada).select_related("produto"))
    reserva = operadores_da_reserva(projetos, capacidades, ordens, fracao_operadores)

    for ordem in ordens:
        produto = ordem.produto
        if not produto or ordem.quantidade_planejada <= 0:
            continue

        # 2 e 3: teto por tempo da linha e teto por insumo em estoque.
        linha = capacidades.get(produto.id)
        if bloqueada:
            teto_tempo = 0
        elif linha is None or produto.tempo_producao_min <= 0:
            teto_tempo = 0
        else:
            # Afastamento de pessoal na rodada derruba o teto da linha:
            # maquina sem os dois operadores do RN-06 nao produz.
            teto_tempo = capacidade_linha_na_rodada(
                linha, rodada, fracao_operadores, fator=fator_satisfacao, projetos=projetos,
                reserva=reserva.get(produto.pk, 0), eventos=ativos, medicoes=medicoes,
            )
        teto_insumo = maximo_produzivel_por_insumo(grupo, produto, rodada)

        # 4: producao parcial, limitada pelo menor dos tres.
        produzida = min(int(ordem.quantidade_planejada), teto_tempo, teto_insumo)

        if produzida < ordem.quantidade_planejada:
            limitador = "tempo de linha" if teto_tempo <= teto_insumo else "matéria-prima"
            if fracao_operadores < 1 and teto_tempo <= teto_insumo:
                limitador = "equipe afastada"
            if (
                linha and fator_satisfacao < 1 and teto_tempo <= teto_insumo
                and teto_tempo < linha.capacidade_com_operadores(fracao_operadores)
            ):
                limitador = (
                    "equipe afastada e satisfação dos funcionários"
                    if fracao_operadores < 1 else "satisfação dos funcionários"
                )
            if bloqueada:
                limitador = "produção bloqueada por evento"
            ajustes.append(
                {
                    "produto": produto,
                    "planejada": int(ordem.quantidade_planejada),
                    "produzida": produzida,
                    "limitador": limitador,
                }
            )

        if produzida > 0:
            consumir_materia_prima_para_producao(
                grupo=grupo, produto=produto, quantidade_planejada=produzida,
                rodada=rodada, medicoes=medicoes,
            )
            # 13.9: custo e o valor da MP consumida, sobre o que saiu.
            custo_unitario = produto.custo_unitario_estimado
            custo_linha = custo_unitario * Decimal(produzida)
            # A rodada pode ter mais de um evento (o sorteado e o do
            # professor): os efeitos se compoem, nao se substituem.
            custo_linha *= fator_percentual(ativos, "custo_producao")
            custo_linha += efeito_absoluto(ativos, "custo_producao")
            ordem.custo_unitario = custo_unitario
            custo_total += custo_linha
            # 5: transferencia para o estoque de acabados.
            adicionar_estoque_produto(
                grupo=grupo, produto=produto, rodada_numero=rodada, quantidade=produzida
            )
        else:
            ordem.custo_unitario = Decimal("0")
            custo_linha = Decimal("0")

        ordem.quantidade_produzida = produzida
        ordem.custo_total = custo_linha
        ordem.save(
            update_fields=["quantidade_produzida", "custo_unitario", "custo_total"]
        )

    return custo_total, ajustes
