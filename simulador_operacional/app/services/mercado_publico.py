"""Catálogo público para a etapa de distribuição (§6.1 e §9.1)."""

from app.geografia import COORDENADAS_PRACAS
from app.models import DemandaCidadeProduto
from app.parametros import CAPACIDADE_CAMINHAO_KG, CUSTO_CARGA_DESCARGA_PRODUTO
from app.services.logistica import calcular_frete


ROTULOS = {
    "Recife": (585, 195, "Recife"),
    "João Pessoa": (585, 125, "J. Pessoa"),
    "Fortaleza": (553, 55, "Fortaleza"),
    "Maceió": (575, 265, "Maceió"),
    "Aracaju": (592, 335, "Aracaju"),
    "São Paulo": (336, 377, "S. Paulo"),
    "Rio de Janeiro": (465, 357, "Rio"),
    "Goiânia": (315, 244, "Goiânia"),
    "Belém": (353, 68, "Belém"),
    "Porto Alegre": (166, 441, "P. Alegre"),
}


def ponto_norte(nome):
    coordenadas = COORDENADAS_PRACAS.get(nome)
    if not coordenadas:
        return None
    lat, lon = coordenadas
    return [round(52 + (lon + 74.5) * 11.8, 1), round(28 + (6 - lat) * 10.6, 1)]


def guia_de_distribuicao(
    form, *, capacidade_kg=CAPACIDADE_CAMINHAO_KG, custo_carga=CUSTO_CARGA_DESCARGA_PRODUTO,
):
    cidades = list(form.fields["cidade"].queryset.order_by("nome", "pk"))
    produtos = list(form.fields["produto"].queryset.prefetch_related("composicoes__materia_prima"))
    demandas = {}
    for cidade, produto, limite in DemandaCidadeProduto.objects.filter(
        cidade__in=cidades, produto__in=produtos,
    ).values_list("cidade_id", "produto_id", "demanda_maxima"):
        demandas.setdefault(cidade, {})[produto] = limite
    return {
        "origem": ponto_norte("Natal"),
        "caminhao_kg": capacidade_kg,
        "produtos_kg": {p.pk: float(p.peso_unitario_kg) for p in produtos},
        "custos_produto": {
            p.pk: float(sum(item.quantidade_por_unidade * item.materia_prima.preco_unitario
                            for item in p.composicoes.all()))
            for p in produtos
        },
        "codigos_produto": {p.pk: p.codigo for p in produtos},
        "cidades": [
            {
                "id": c.pk, "nome": c.nome, "distancia": c.distancia_km,
                "demanda": c.demanda, "limites": demandas.get(c.pk, {}),
                "frete_viagem": float(calcular_frete(c.distancia_km, capacidade_kg, capacidade_kg=capacidade_kg, custo_carga=custo_carga)["custo"]),
                "ponto": ponto_norte(c.nome), "rotulo": ROTULOS.get(c.nome),
            }
            for c in cidades
        ],
    }
