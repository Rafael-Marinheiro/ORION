"""Fichas de consulta no fluxo de decisões, sem alterar o cenário."""

from collections import Counter
from decimal import Decimal

from django.db.models import Prefetch

from ..models import Cidade, ComposicaoProduto, MateriaPrima, Produto

PRODUTOS = {
    "A": ("Módulo Atlas", "Módulo de montagem industrial para reposição e integração em linha."),
    "B": ("Composto Brisa", "Lote de composto de processo com janela curta de uso."),
    "C": ("Conjunto Cobalto", "Conjunto estrutural pesado para instalações industriais."),
}

DESCRICOES_MATERIAS_PRIMAS = {
    "MP1": "Liga-base usada nos três produtos do catálogo.",
    "MP2": "Matriz para compor e estabilizar lotes de A, B e C.",
    "MP3": "Aditivo usado nos produtos A e B.",
    "MP4": "Reforço aplicado aos produtos A e C.",
}


def montar_catalogo(saldos_mp, saldos_produto, fornecedor_valido):
    """Usa os saldos do grupo e as mesmas restrições da compra."""
    estoque_mp = {saldo.materia_prima_id: saldo.quantidade_kg for saldo in saldos_mp}
    estoque_produto = Counter()
    for lote in saldos_produto:
        estoque_produto[lote.produto_id] += lote.quantidade

    pracas = list(Cidade.objects.filter(demanda__gt=0).order_by("nome"))
    materias_primas = []
    for materia in MateriaPrima.objects.filter(ativa=True).prefetch_related("fornecedores"):
        fornecedores_cadastrados = {cidade.pk for cidade in materia.fornecedores.all()}
        fornecedores = [
            cidade for cidade in pracas
            if (not fornecedores_cadastrados or cidade.pk in fornecedores_cadastrados)
            and fornecedor_valido(materia, cidade)
        ]
        materias_primas.append({
            "materia": materia,
            "descricao": DESCRICOES_MATERIAS_PRIMAS.get(materia.codigo, ""),
            "fornecedores": fornecedores,
            "saldo": estoque_mp.get(materia.pk, Decimal("0")),
        })

    composicoes = ComposicaoProduto.objects.select_related("materia_prima").order_by(
        "materia_prima__codigo"
    )
    produtos = []
    for produto in Produto.objects.filter(ativo=True).prefetch_related(
        Prefetch("composicoes", queryset=composicoes)
    ):
        nome, descricao = PRODUTOS.get(produto.codigo, (produto.nome, ""))
        receita = []
        limites = {}
        custo = Decimal("0")
        for item in produto.composicoes.all():
            materia = item.materia_prima
            saldo = estoque_mp.get(materia.pk, Decimal("0"))
            quantidade = item.quantidade_por_unidade
            rotulo = str(materia)
            receita.append({"materia": rotulo, "quantidade": quantidade, "saldo": saldo})
            custo += quantidade * materia.preco_unitario
            if quantidade > 0:
                limites[rotulo] = int(saldo // quantidade)

        limite = min(limites.values(), default=0)
        produtos.append({
            "produto": produto,
            "nome": nome,
            "descricao": descricao,
            "receita": receita,
            "custo": custo,
            "peso": produto.peso_unitario_kg,
            "validade": (produto.validade_rodadas or 1) if produto.perecivel else None,
            "saldo": estoque_produto[produto.pk],
            "limite_insumos": limite,
            "limitantes": [rotulo for rotulo, maximo in limites.items() if maximo == limite],
        })

    return {"materias_primas": materias_primas, "produtos": produtos}
