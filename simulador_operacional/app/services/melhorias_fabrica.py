"""Projetos opcionais e unidades de medição do piloto da fábrica."""

from dataclasses import dataclass
from decimal import Decimal

from app.modelos_operacao import ProjetoSetorialGrupo
from app.parametros import CUSTO_MAQUINA

Setor = ProjetoSetorialGrupo.Setor
CENTAVOS = Decimal("0.01")
GANHO_TROCA = Decimal("0.08")
MAQUINAS_CELULA = 2
PROTECAO_FALHA = Decimal("0.50")
CAPACIDADE_ESTANTES_KG = 120000
CAPACIDADE_BAIA_KG = 120000
DESCONTO_BAIA = Decimal("0.15")
PROTECAO_AVARIA = Decimal("0.30")
PROTECAO_RETENCAO = Decimal("0.20")
ECONOMIA_DOCA_VIAGEM = Decimal("100")
PONTOS_CENTRO = 2
PROTECAO_ERGONOMIA = Decimal("2")
LIMITE_OPERADORES_RESERVA = 4


@dataclass(frozen=True)
class Melhoria:
    area: str
    custo: Decimal
    efeito: str
    estatistica: str
    posicao: tuple[float, float, float]
    precisa_linha: bool = False
    modulo_extra: str = ""


MELHORIAS = {
    Setor.TROCA_RAPIDA: Melhoria("Produção", Decimal("9000"), "+8 pontos percentuais de capacidade nominal na linha escolhida.", "Minutos equivalentes acrescentados", (31, 30.6, 7.5), True),
    Setor.CELULA: Melhoria("Produção", 2 * CUSTO_MAQUINA, "Dois equipamentos acrescentam até 800 min nominais por rodada na linha escolhida. Precisam de quatro operadores disponíveis (R$ 7.200 de folha por rodada se forem novas contratações).", "Minutos nominais da célula em operação", (41.3, 30.6, 8.1), True),
    Setor.MANUTENCAO: Melhoria("Produção", Decimal("8000"), "Recupera metade dos minutos perdidos em falhas parciais na linha escolhida. Com perda de 20%, a linha opera a 90% da capacidade disponível.", "Minutos recuperados em falha parcial", (51.1, 30.6, 7.2), True, "eventos_estendidos"),
    Setor.ESTANTES: Melhoria("Armazém", Decimal("8500"), "+120 t de espaço interno. As unidades de A e C nas novas posições têm 15% de desconto na taxa de armazenagem de 2%.", "kg internos adicionais e economia de armazenagem", (64.7, 39.1, 8)),
    Setor.BAIA_MP: Melhoria("Armazém", Decimal("6000"), "15% de desconto sobre a taxa de armazenagem de insumos para até 120 t ocupadas na baia.", "Economia de armazenagem de insumos", (75.7, 39.1, 7.4)),
    Setor.INVENTARIO: Melhoria("Armazém", Decimal("7000"), "Reduz em 30% a parcela perdida por quebra de estoque na fábrica. Um evento de 10% passa a 7%.", "Unidades preservadas e valor da perda evitada", (86.6, 39.1, 7.3)),
    Setor.CONSOLIDACAO: Melhoria("Expedição", Decimal("12000"), "Agrupa envios da equipe para a mesma praça. Duas cargas de 6 t podem ocupar uma viagem de 12 t.", "Viagens evitadas e economia de frete", (64.9, 72.4, 7.3)),
    Setor.ROTAS: Melhoria("Expedição", Decimal("8000"), "Reduz a retenção em 20% do percentual do evento. Greve de 30% passa a 24% e enchentes de 20% passam a 16%.", "Unidades de produtos e kg de insumos que chegam no prazo", (82.6, 72.4, 7.3)),
    Setor.DOCAS: Melhoria("Expedição", Decimal("4000"), "Reduz de R$ 500 para R$ 400 o custo fixo de carga e descarga de cada viagem de produtos.", "Economia de carga e descarga", (76.7, 63.5, 7.6)),
    Setor.TREINAMENTO: Melhoria("Equipe", Decimal("7000"), "Treinamento contratado rende 7 pontos de satisfação em vez de 5. O treinamento continua a R$ 12.000 por rodada.", "Pontos adicionais de satisfação", (23.4, 76.5, 7.6), modulo_extra="pessoas"),
    Setor.ERGONOMIA: Melhoria("Equipe", Decimal("8000"), "Recupera até 2 pontos de satisfação perdidos por sobrecarga. Uma perda de 6 passa a 4.", "Pontos de satisfação preservados", (35.5, 76.5, 7.5), modulo_extra="pessoas"),
    Setor.RESERVA: Melhoria("Equipe", Decimal("7000"), "Realoca até quatro operadores disponíveis de linhas sem uso para cobrir ausências. A realocação mantém dois operadores por máquina.", "Operadores realocados e minutos recuperados", (47.7, 76.5, 7.2), modulo_extra="pessoas"),
}

AREAS = ("Produção", "Armazém", "Expedição", "Equipe")
# Posição dos pés das peças na imagem orion-fabrica-setorial.png.
LINHAS_Y = {"A": 30.6, "B": 42.8, "C": 54.7}


def projetos_novos_ativos(grupo, rodada):
    if not grupo.jogo_id or not grupo.jogo.config.infraestrutura:
        return {}
    return {
        projeto.setor: projeto for projeto in grupo.projetos_setoriais.filter(
            setor__in=MELHORIAS, rodada_aquisicao__lt=rodada,
        )
        if not MELHORIAS[projeto.setor].modulo_extra
        or getattr(grupo.jogo.config, MELHORIAS[projeto.setor].modulo_extra)
    }


def ganho(medicoes, setor, unidade, valor):
    if medicoes is None or not valor:
        return
    valores = medicoes.setdefault(str(setor), {})
    acumulado = Decimal(valores.get(unidade, 0)) + Decimal(valor)
    valores[unidade] = str(acumulado.quantize(CENTAVOS).normalize())


def medicao_publicada(dados):
    return [
        {"nome": Setor(codigo).label, "valores": [(unidade, Decimal(valor)) for unidade, valor in itens.items()]}
        for codigo, itens in dados.get("ganhos", {}).items() if codigo in MELHORIAS
    ]


def contexto_melhorias(grupo, rodada):
    if not grupo.jogo_id or not grupo.jogo.config.infraestrutura:
        return {}
    projetos = {
        projeto.setor: projeto
        for projeto in grupo.projetos_setoriais.filter(
            setor__in=MELHORIAS, rodada_aquisicao__lte=rodada
        ).select_related("linha")
    }
    areas = {area: [] for area in AREAS}
    for i, (codigo, ficha) in enumerate(MELHORIAS.items()):
        ligado = not ficha.modulo_extra or getattr(grupo.jogo.config, ficha.modulo_extra)
        projeto = projetos.get(codigo)
        x, y, largura = ficha.posicao
        linha = projeto.linha.codigo if projeto and projeto.linha else ""
        locais_por_linha = (
            {codigo: {"x": x, "y": piso, "largura": largura} for codigo, piso in LINHAS_Y.items()}
            if ficha.precisa_linha else {}
        )
        local = locais_por_linha.get(linha) if ficha.precisa_linha else {"x": x, "y": y, "largura": largura}
        areas[ficha.area].append({
            "codigo": codigo, "nome": codigo.label, "ficha": ficha, "projeto": projeto,
            "ativo": ligado and projeto is not None and projeto.rodada_ativacao <= rodada,
            "habilitado": ligado, "coluna": (i % 3) * 50, "linha_atlas": (i // 3) * 100 / 3,
            "local": local, "linha_codigo": linha, "locais_por_linha": locais_por_linha,
        })
    return areas


def afeta_linha(projetos, codigo, linha):
    projeto = projetos.get(codigo)
    return bool(projeto and projeto.linha_id == linha.produto_id)


def operadores_da_reserva(projetos, linhas, ordens, fracao):
    if Setor.RESERVA not in projetos or fracao >= 1:
        return {}
    planejadas = {ordem.produto_id for ordem in ordens if ordem.quantidade_planejada > 0}
    disponiveis = min(LIMITE_OPERADORES_RESERVA, sum(
        int(linha.operadores * fracao) for linha in linhas.values() if linha.produto_id not in planejadas
    ))
    alocacoes = {}
    for produto_id in sorted(planejadas & linhas.keys()):
        linha = linhas[produto_id]
        lotacao = min(linha.operadores, linha.maquinas * 2)
        falta = max(0, lotacao - int(linha.operadores * fracao))
        alocados = min(falta, disponiveis)
        alocacoes[produto_id] = alocados
        disponiveis -= alocados
    return alocacoes


def capacidade_armazenagem_extra(projetos):
    return CAPACIDADE_ESTANTES_KG if Setor.ESTANTES in projetos else 0
