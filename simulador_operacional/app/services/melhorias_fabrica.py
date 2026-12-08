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

# --- Catalogo v2, revisao de 07/12/2026 ------------------------------------
#
# REGRAS NOVAS, DE RAFAEL. NAO SAO DO DR. PIO -- o 14 nao conhece nenhum dos
# quatro projetos abaixo, e os numeros vem do catalogo revisado
# (docs/prototipo-evolucao/aprimoramentos/data/catalogo.json). Dependem de
# ratificacao; ver docs/MIGRACAO_APRIMORAMENTOS_V2.md.
REDUCAO_DOSAGEM = Decimal("0.05")
DESCONTO_ARMAZENAGEM_REGIONAL = Decimal("0.25")
PONTOS_VALORIZACAO = 2
CARGA_VALORIZACAO = (Decimal("0.65"), Decimal("0.80"))
CUSTO_TREINAMENTO_CAPACITADO = Decimal("9000")


@dataclass(frozen=True)
class Melhoria:
    area: str
    custo: Decimal
    efeito: str
    estatistica: str
    precisa_linha: bool = False
    modulo_extra: str = ""
    precisa_praca: bool = False


MELHORIAS = {
    Setor.TROCA_RAPIDA: Melhoria("Produção", Decimal("9000"), "+8 pontos percentuais de capacidade nominal na linha escolhida.", "Minutos equivalentes acrescentados", True),
    Setor.DOSAGEM: Melhoria("Produção", Decimal("16000"), "Reduz em 5% o consumo de insumos da linha escolhida. A receita e o peso do produto não mudam: o que cai é o quanto a linha retira do estoque para produzir a mesma unidade.", "kg de insumo economizados", True),
    Setor.MANUTENCAO: Melhoria("Produção", Decimal("8000"), "Recupera metade dos minutos perdidos em falhas parciais na linha escolhida. Com perda de 20%, a linha opera a 90% da capacidade disponível.", "Minutos recuperados em falha parcial", True, "eventos_estendidos"),
    Setor.ARMAZENAGEM_REGIONAL: Melhoria("Armazém", Decimal("8500"), "A taxa de armazenagem do estoque de A e C parado na praça escolhida cai de 2% para 1,5%.", "R$ de armazenagem evitada na praça", precisa_praca=True),
    Setor.BAIA_MP: Melhoria("Armazém", Decimal("6000"), "15% de desconto sobre a taxa de armazenagem de insumos para até 120 t ocupadas na baia.", "Economia de armazenagem de insumos"),
    Setor.INVENTARIO: Melhoria("Armazém", Decimal("7000"), "Reduz em 30% a parcela perdida por quebra de estoque na fábrica. Um evento de 10% passa a 7%.", "Unidades preservadas e valor da perda evitada"),
    Setor.CONSOLIDACAO: Melhoria("Expedição", Decimal("12000"), "Agrupa envios da equipe para a mesma praça. Duas cargas de 6 t podem ocupar uma viagem de 12 t.", "Viagens evitadas e economia de frete"),
    Setor.ROTAS: Melhoria("Expedição", Decimal("8000"), "Reduz a retenção em 20% do percentual do evento. Greve de 30% passa a 24% e enchentes de 20% passam a 16%.", "Unidades de produtos e kg de insumos que chegam no prazo"),
    Setor.DOCAS: Melhoria("Expedição", Decimal("4000"), "Reduz de R$ 500 para R$ 400 o custo fixo de carga e descarga de cada viagem de produtos.", "Economia de carga e descarga"),
    Setor.CAPACITACAO: Melhoria("Equipe", Decimal("7000"), "O treinamento por rodada passa a custar R$ 9.000 em vez de R$ 12.000, rendendo os mesmos 5 pontos de satisfação.", "R$ economizados em treinamento", modulo_extra="pessoas"),
    Setor.ERGONOMIA: Melhoria("Equipe", Decimal("8000"), "Recupera até 2 pontos de satisfação perdidos por sobrecarga. Uma perda de 6 passa a 4.", "Pontos de satisfação preservados", modulo_extra="pessoas"),
    Setor.VALORIZACAO: Melhoria("Equipe", Decimal("7000"), "Acrescenta 2 pontos de satisfação nas rodadas em que a equipe produziu de fato e a carga de trabalho ficou entre 65% e 80%.", "Pontos de satisfação acrescentados", modulo_extra="pessoas"),
}

# Projetos que SAIRAM da oferta, e que o codigo continua conhecendo.
#
# Uma turma em andamento pode ter pago por qualquer um dos quatro. Tirar a ficha
# daqui nao devolveria o dinheiro: faria `projetos_novos_ativos` deixar de
# retornar o projeto (o filtro e `setor__in`), e a equipe perderia em silencio
# o efeito que comprou, no meio do jogo. `medicao_publicada` tambem some com o
# que nao reconhece, e relatorio de rodada passada ficaria sem o ganho.
#
# O que o catalogo v2 decide e o que esta A VENDA. O que o jogo SABE ler e
# maior que isso, e tem de continuar sendo.
LEGADO = {
    Setor.CELULA: Melhoria("Produção", 2 * CUSTO_MAQUINA, "Dois equipamentos acrescentam até 800 min nominais por rodada na linha escolhida. Precisam de quatro operadores disponíveis (R$ 7.200 de folha por rodada se forem novas contratações).", "Minutos nominais da célula em operação", True),
    Setor.ESTANTES: Melhoria("Armazém", Decimal("8500"), "+120 t de espaço interno. As unidades de A e C nas novas posições têm 15% de desconto na taxa de armazenagem de 2%.", "kg internos adicionais e economia de armazenagem"),
    Setor.TREINAMENTO: Melhoria("Equipe", Decimal("7000"), "Treinamento contratado rende 7 pontos de satisfação em vez de 5. O treinamento continua a R$ 12.000 por rodada.", "Pontos adicionais de satisfação", modulo_extra="pessoas"),
    Setor.RESERVA: Melhoria("Equipe", Decimal("7000"), "Realoca até quatro operadores disponíveis de linhas sem uso para cobrir ausências. A realocação mantém dois operadores por máquina.", "Operadores realocados e minutos recuperados", modulo_extra="pessoas"),
}

# Tudo que o jogo sabe ler. A oferta e `MELHORIAS`; a leitura e esta.
CONHECIDOS = {**MELHORIAS, **LEGADO}

AREAS = ("Produção", "Armazém", "Expedição", "Equipe")

# Quais aprimoramentos tem cena propria em static/img/melhorias/.
#
# Os doze do catalogo v2 tem. Os quatro de LEGADO nao: as cenas novas retratam
# os SUBSTITUTOS, e a do centro de treinamento retrata o centro de capacitacao.
# Dar a cena nova ao projeto antigo mostraria ao aluno a arte de um
# aprimoramento com a regra de outro.
COM_ARTE = frozenset(MELHORIAS)


def projetos_novos_ativos(grupo, rodada):
    if not grupo.jogo_id or not grupo.jogo.config.infraestrutura:
        return {}
    return {
        projeto.setor: projeto for projeto in grupo.projetos_setoriais.filter(
            setor__in=CONHECIDOS, rodada_aquisicao__lt=rodada,
        )
        if not CONHECIDOS[projeto.setor].modulo_extra
        or getattr(grupo.jogo.config, CONHECIDOS[projeto.setor].modulo_extra)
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
        for codigo, itens in dados.get("ganhos", {}).items() if codigo in CONHECIDOS
    ]


def contexto_melhorias(grupo, rodada):
    if not grupo.jogo_id or not grupo.jogo.config.infraestrutura:
        return {}
    projetos = {
        projeto.setor: projeto
        for projeto in grupo.projetos_setoriais.filter(
            setor__in=CONHECIDOS, rodada_aquisicao__lte=rodada
        ).select_related("linha", "praca")
    }
    # A oferta e o catalogo v2. Um projeto de LEGADO so aparece se a equipe o
    # tem: quem comprou continua vendo o que paga, sem poder comprar de novo.
    catalogo = dict(MELHORIAS)
    for codigo in LEGADO:
        if codigo in projetos:
            catalogo[codigo] = LEGADO[codigo]
    areas = {area: [] for area in AREAS}
    for codigo, ficha in catalogo.items():
        ligado = not ficha.modulo_extra or getattr(grupo.jogo.config, ficha.modulo_extra)
        projeto = projetos.get(codigo)
        linha = projeto.linha.codigo if projeto and projeto.linha else ""
        areas[ficha.area].append({
            "codigo": codigo, "nome": codigo.label, "ficha": ficha, "projeto": projeto,
            "ativo": ligado and projeto is not None and projeto.rodada_ativacao <= rodada,
            "habilitado": ligado, "tem_arte": codigo in COM_ARTE,
            "linha_codigo": linha,
            "praca_nome": projeto.praca.nome if projeto and projeto.praca else "",
            "aposentado": codigo in LEGADO,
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
