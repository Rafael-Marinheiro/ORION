"""Parametros economicos da simulacao, rastreaveis a especificacao.

Cada constante aqui aponta para o trecho de `_documentacao/TXT/` que a define.
Quem mudar um valor deve mudar a referencia junto -- ou registrar a divergencia
em `docs/GUIA_IMPLEMENTACAO.md`.

Estavam duplicadas em `views.py` e em `management/commands/fechar_rodadas.py`,
com risco de divergirem em silencio.
"""

from decimal import Decimal

# 14.2.4 e 14.3: "Salario por funcionario: R$ 1.800,00/mes".
SALARIO_OPERADOR_MENSAL = Decimal("1800")

# A rodada e o periodo de competencia da folha, e nao um numero de semanas.
#
# O RN-06 diz que a rodada "representa uma semana", mas quem define a data de
# encerramento e o professor, livremente: uma rodada pode durar uma aula, um
# dia ou uma semana de calendario. Converter o salario por tempo decorrido
# amarraria a economia do jogo ao relogio de parede, e o custo da mesma
# decisao mudaria conforme o professor mexesse no prazo. Entao cada rodada
# fecha uma folha, e o valor e o do documento, sem conversao.
CUSTO_OPERADOR_POR_RODADA = SALARIO_OPERADOR_MENSAL

# 11.2 e RN-04: "multado em 10% sobre o valor disponivel em caixa ao final da
# rodada anterior".
PERCENTUAL_PENALIDADE_SEM_SUBMISSAO = Decimal("0.10")

# 14.4.1: "rendimento fixo de 1,5% por rodada".
TAXA_APLICACAO_FINANCEIRA_RODADA = Decimal("0.015")

# 13.4: "Cada maquina opera 400 minutos por rodada". Decisao B3 do guia.
MINUTOS_POR_MAQUINA_RODADA = 400

# 14.3: "Cada maquina em operacao exige dois funcionarios".
OPERADORES_POR_MAQUINA = 2

# 13.4: parque de largada por linha -- 15 maquinas para A, 15 para B, 10
# para C, totalizando as 40 do RN-02.
MAQUINAS_INICIAIS_POR_PRODUTO = {"A": 15, "B": 15, "C": 10}

# --- Logistica -------------------------------------------------------------
#
# Os valores sao os do 7.2 -- R$ 1,50 por km e R$ 0,50 de desconto por km --,
# e o que mudou em 2026-09-24 foi a UNIDADE que eles multiplicam: viagem de
# caminhao, nao quilo. Ao pe da letra, 500 kg de MP3 valendo R$ 4.000 custavam
# R$ 750.000 de frete (o proprio exemplo do 7.2.1), e uma unidade do produto A
# pagava R$ 204.360 de frete de insumo contra um caixa inicial de R$ 1.000.000
# fixado no 5. Ver D10 no guia.
#
# Produto acabado: o 9.2a exige proporcionalidade a distancia e volume, sem
# dar taxa; a calibracao do ORION usa referencia de carga geral da ANTT,
# arredondada para a aula.
CAPACIDADE_CAMINHAO_KG = 12000
CUSTO_VIAGEM_MP_POR_KM = Decimal("1.50")
CUSTO_VIAGEM_PRODUTO_POR_KM = Decimal("5.00")
CUSTO_CARGA_DESCARGA_PRODUTO = Decimal("500.00")

# 7.2.1: desconto por remessa cruzada. Fisicamente e o frete de retorno --
# o caminhao que levou produto volta carregado em vez de voltar vazio.
DESCONTO_RETORNO_POR_KM = Decimal("0.50")

# --- Variedade de eventos --------------------------------------------------
#
# Ate 14/10/2026 o sorteio usava os pesos do 8.4 e PENALIZAVA o evento
# recente em vez de bloquea-lo. O motivo era bom: cooldown duro achata
# pesos diferentes -- com 3 eventos de pesos 60/30/10, bloquear 2 rodadas
# os transforma em 33/33/33, destruindo a configuracao em silencio.
#
# A decisao de 14/10 tirou o chao dessa objecao: todos os eventos passaram
# a ter a MESMA chance. Nao ha mais peso a preservar, entao o cooldown duro
# -- que e o que o professor pediu e o que o aluno percebe -- passa a ser a
# ferramenta certa. Com 18 eventos no pool e 3 rodadas de bloqueio, sobram
# ao menos 15 candidatos em qualquer rodada.
#
# PENDENTE DE RATIFICACAO: o 8.4 define probabilidades distintas
# (15/20/20/15/15/15). A coluna continua gravada no banco, fiel ao
# documento; o que mudou foi a POLITICA de sorteio. Se o autor recusar,
# voltar e trocar `uniforme=True` por `uniforme=False` em `sortear_evento`.
COOLDOWN_EVENTO_RODADAS = 3

# RN-10 preve "ate 2 eventos aleatorios simultaneos". A chance de a rodada
# sair com dois, em vez de um.
CHANCE_EVENTO_DUPLO = 0.30

# RN-10: no maximo dois eventos por rodada, somando o do professor e os
# sorteados.
MAXIMO_EVENTOS_POR_RODADA = 2

# --- Classificacao multicriterio (12) --------------------------------------
#
# Pesos dos cinco eixos, tabela 12.4. Somam 1.
PESOS_EIXOS = {
    "EO": Decimal("0.30"),
    "DF": Decimal("0.25"),
    "EE": Decimal("0.15"),
    "SD": Decimal("0.20"),
    "DS": Decimal("0.10"),
}

# Pesos internos: 12.3.1 (F), 12.3.2 (W) e 12.3.4 (S).
PESOS_EO = (Decimal("0.4"), Decimal("0.4"), Decimal("0.2"))
PESOS_DF = (Decimal("0.4"), Decimal("0.3"), Decimal("0.3"))
PESOS_DS = (Decimal("0.5"), Decimal("0.3"), Decimal("0.2"))

# SD nao tem pesos internos: o 12.3.4 traz titulo e glosa do SD sobre a
# formula do DS, e a formula do SD nao existe em nenhum dos 15 documentos.
# O Product Owner definiu em 2026-09-23 "vendidas / soma das demandas
# maximas de todas as pracas". O denominador virou a capacidade de venda da
# planta (13.5) em 2026-09-24: o mercado do 9.1 soma 198.000 unidades por
# rodada contra 5.300 da planta do 13.4, entao o eixo ficava preso em
# [0; 2,68] e contribuia no maximo 0,54 de 100. Ver `satisfacao_demanda`,
# que traz a medicao, e B12 no guia.

# 12.3.4, DS3: "Produtos Enviados para pracas <= 1.000 km / Total Enviado".
# Com a base do 9.1 o limiar discrimina de verdade -- Recife (290 km) e
# Fortaleza (527 km) contam, Sao Paulo (2.896 km) e Porto Alegre (4.034 km)
# nao. Era 200 km enquanto o mapa era regional e o limiar do documento
# ficava inerte; voltou ao valor do 12.3.4 junto com a base.
DISTANCIA_REGIONAL_KM = 1000

# --- Marketing (14.1) ------------------------------------------------------
#
# Mc = 1 + 0,20 x ln(1 + Ic) / ln(1 + 10000), com Ic limitado ao teto:
# "Investimentos superiores a R$ 10.000,00 nao geram aumento adicional".
#
# A tabela de exemplo do 14.1.3 traz VALORES ILUSTRATIVOS, nao resultados
# reais -- confirmado pelo Product Owner em 2026-09-24. Ela nao reproduz esta
# formula (declara 1,038 para R$ 1.000 onde a formula da 1,150) e salta de
# 1,051 para 1,200 entre R$ 5.000 e R$ 10.000, degrau que nenhuma curva
# logaritmica produz. A coluna ln(1+Ic) da tabela, essa, esta correta, e os
# dois extremos batem (1,000 e 1,200): so o meio nao deriva da conta.
# Nao serve de gabarito: vale a formula.
INVESTIMENTO_MARKETING_TETO = Decimal("10000")
GANHO_MAXIMO_MARKETING = Decimal("0.20")

# --- Armazenagem (6.4 e 7.4) -----------------------------------------------
#
# "Sera aplicado um custo de 2% sobre o valor de producao unitario de cada
# unidade estocada" (6.4) e os mesmos 2% "sobre o valor de compra das MPs
# estocadas" (7.4). O 6.4 isenta o perecivel: ele nao foi feito para ficar
# estocado. RN-07: nao ha limite minimo nem maximo de estoque.
CUSTO_ARMAZENAGEM_PERCENT = Decimal("2")

# --- Investimentos: limites (14.2.1 e RN-09) -------------------------------
#
# 14.2.1: "ate 50% sobre a quantidade inicial instalada", por restricao fisica
# do espaco industrial, "fixo durante toda a simulacao". O limite e sobre o
# parque do grupo, nao por linha de produto -- o que acaba e o galpao.
# 14.2.4: "Custo por maquina: valor FIXADO PELO SIMULADOR (ex: R$ 8.000,00)".
# O valor e exemplo; quem fixa e o sistema, nao o aluno -- ate 2026-09-24 o
# preco vinha do formulario e dava para comprar 20 maquinas por R$ 1,00.
CUSTO_MAQUINA = Decimal("8000")

LIMITE_EXPANSAO_MAQUINAS = Decimal("0.5")

# RN-09 (5): "Saldo negativo (fluxo de caixa negativo) por duas rodadas
# consecutivas implica na restricao de investimento."
RODADAS_CAIXA_NEGATIVO_PARA_RESTRICAO = 2

# RN-05: a compra de MP por rodada vai ate "150% do consumo estimado da
# producao". O documento nao define "consumo estimado" -- e a unica mencao
# ao termo nos quinze documentos. A linha de cima da mesma tabela mede a
# producao por "capacidade da planta x numero de turnos", e o RN-06 diz que
# a rodada e um turno unico: o consumo estimado e o que as linhas consomem
# rodando cheias por uma rodada. Decisao do projeto, ver `limite_de_compra`.
LIMITE_COMPRA_MP = Decimal("1.5")


# --- Financiamento compulsorio ---------------------------------------------
#
# REGRA NOVA, DE RAFAEL (07/12/2026). NAO E DO DR. PIO.
#
# A documentacao nao tem regra de emprestimo. O que ela tem e o RN-09 do 5 --
# "saldo negativo (fluxo de caixa negativo) por duas rodadas consecutivas
# implica na restricao de investimento" -- e, no 11.3.d, a mencao a
# "pagamentos e recebimentos relacionados a financiamentos", que o documento
# nunca define. Esta regra ocupa esse espaco; ela precisa de ratificacao.
#
# O enunciado: a equipe que fecha a rodada com caixa negativo toma um
# emprestimo compulsorio. Dividido em UMA rodada, os juros sao de 3,5% por
# rodada; cada rodada a mais de parcelamento acrescenta 0,1 ponto percentual,
# ate o teto de 5,0%.
#
#   1 parcela  -> 3,5%     6 parcelas  -> 4,0%     16 parcelas -> 5,0%
#
# O teto e atingido em 16 parcelas: 3,5 + 0,1 x 15 = 5,0. Como o ciclo vai no
# maximo a 15 rodadas, o teto so aparece em parcelamento que passa do jogo --
# por isso o parcelamento tambem e limitado pelas rodadas que restam.
JUROS_FINANCIAMENTO_BASE = Decimal("0.035")
JUROS_FINANCIAMENTO_POR_PARCELA_EXTRA = Decimal("0.001")
JUROS_FINANCIAMENTO_TETO = Decimal("0.05")
