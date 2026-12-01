"""Capacidades do módulo opcional de infraestrutura por setor da fábrica."""

from decimal import Decimal

from app.modelos_operacao import InfraestruturaArmazenagemGrupo, ProjetoSetorialGrupo
from app.parametros import CAPACIDADE_CAMINHAO_KG
from .melhorias_fabrica import capacidade_armazenagem_extra, projetos_novos_ativos

ARMAZEM_BASE_KG = 240000
ARMAZEM_AMPLIADO_KG = 360000
CAMINHAO_AMPLIADO_KG = 18000
FATOR_AUTOMACAO = Decimal("1.15")
CUSTOS_PROJETOS = {
    ProjetoSetorialGrupo.Setor.FRETE: Decimal("48000"),
    ProjetoSetorialGrupo.Setor.PRODUCAO: Decimal("60000"),
}


def infraestrutura_habilitada(grupo):
    return bool(grupo.jogo_id and grupo.jogo.config.infraestrutura)


def projeto_ativo(grupo, setor, rodada):
    return infraestrutura_habilitada(grupo) and grupo.projetos_setoriais.filter(
        setor=setor, rodada_aquisicao__lt=rodada
    ).exists()


def capacidade_frete_kg(grupo, rodada):
    if projeto_ativo(grupo, ProjetoSetorialGrupo.Setor.FRETE, rodada):
        return CAMINHAO_AMPLIADO_KG
    return CAPACIDADE_CAMINHAO_KG


def fator_automacao(grupo, rodada):
    if projeto_ativo(grupo, ProjetoSetorialGrupo.Setor.PRODUCAO, rodada):
        return FATOR_AUTOMACAO
    return Decimal("1")


def lotes_armazenagem(grupo, capacidade_kg):
    capacidade_restante = Decimal(capacidade_kg)
    lotes = grupo.estoques_produto.filter(
        produto__perecivel=False, quantidade__gt=0
    ).select_related("produto")
    for lote in lotes:
        peso = lote.produto.peso_unitario_kg
        internas = min(lote.quantidade, int(capacidade_restante // peso)) if peso else lote.quantidade
        capacidade_restante -= internas * peso
        yield lote, peso, internas


def contexto_infraestrutura(grupo, rodada, *, medir_ocupacao=False):
    if not infraestrutura_habilitada(grupo):
        return {}
    projetos = {
        projeto.setor: projeto
        for projeto in grupo.projetos_setoriais.filter(rodada_aquisicao__lte=rodada)
    }
    projetos["armazenagem"] = InfraestruturaArmazenagemGrupo.objects.filter(
        grupo=grupo, rodada_aquisicao__lte=rodada
    ).first()
    setores = {}
    for setor, base, ampliada in (
        ("armazenagem", ARMAZEM_BASE_KG, ARMAZEM_AMPLIADO_KG),
        ("frete", CAPACIDADE_CAMINHAO_KG, CAMINHAO_AMPLIADO_KG),
        ("producao", 100, 115),
    ):
        projeto = projetos.get(setor)
        ativo = projeto is not None and projeto.rodada_ativacao <= rodada
        setores[setor] = {
            "projeto": projeto, "ativo": ativo, "capacidade": ampliada if ativo else base,
            "base": base, "ampliada": ampliada,
        }
    extra = capacidade_armazenagem_extra(projetos_novos_ativos(grupo, rodada))
    setores["armazenagem"]["capacidade"] += extra
    setores["armazenagem"]["ampliada"] += extra
    if medir_ocupacao:
        armazem = setores["armazenagem"]
        armazem["ocupado"] = Decimal("0")
        armazem["excedente"] = Decimal("0")
        for lote, peso, internas in lotes_armazenagem(grupo, armazem["capacidade"]):
            armazem["ocupado"] += peso * internas
            armazem["excedente"] += peso * (lote.quantidade - internas)
    return setores
