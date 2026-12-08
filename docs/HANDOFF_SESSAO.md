# Handoff — continuar a implementação do ORION

> Cole o conteúdo abaixo (da linha `---` em diante) como primeira mensagem da
> nova sessão. Ele é auto-contido: não depende de nada do histórico anterior.

---

Você vai continuar a implementação do ORION, um simulador operacional
acadêmico em Django. Responda sempre em português do Brasil.

## Onde está o trabalho

O código vive em `C:\Projetos\ORION`. O trabalho recente está na `main`; o
último marco é a integração das evoluções de UI do v0 (PR #73).

## Estado verificado

Em 2026-12-07 a suíte inteira rodou: **638 testes**. Nessa data entraram seis
regras novas, **todas de Rafael e nenhuma do Dr. Pio** — teto de 15 rodadas,
empréstimo compulsório por caixa negativo e as quatro do catálogo v2 de
aprimoramentos. Antes de mexer em qualquer uma delas, leia:

- `docs/RATIFICACOES_PENDENTES.md`, itens 8 a 13 — a pergunta de cada regra e
  o custo de reverter;
- `docs/REGRAS_11-2_E_RODADAS.md` — §11.2, teto de rodadas e financiamento;
- `docs/MIGRACAO_APRIMORAMENTOS_V2.md` — catálogo v2 e por que os códigos
  antigos **continuam no enum**.

A regra que mais importa aqui: **o que sai do catálogo é a oferta, não o
conhecimento do código**. `MELHORIAS` é o que está à venda, `CONHECIDOS` é o
que o jogo sabe ler. Toda consulta que lê o que a equipe comprou usa
`CONHECIDOS` — trocar por `MELHORIAS` faz uma turma em andamento perder, sem
erro algum, o aprimoramento que pagou.

Uma pegadinha do ambiente: `coverage` **não está na imagem do Docker**. Para
rodar os gates localmente, instale antes:

```bash
docker compose run --rm web sh -c "pip install -q coverage==7.6.1 && python -m coverage run --rcfile=../.coveragerc-critical manage.py test app --settings=simulador_operacional.settings_test"
```

A suíte sozinha não precisa disso:

```bash
docker compose run --rm web python manage.py test app --settings=simulador_operacional.settings_test
```

## Regras de trabalho, não negociáveis

- **Testes sempre via Docker.** Nunca crie venv local. Nunca rode `pytest` ou
  `manage.py test` fora do contêiner.
- **Nunca faça push nem abra PR** sem o Rafael pedir explicitamente.
- **Um commit por item**, mensagem em português, terminando com
  `Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>`.
- **Rode a suíte antes de cada commit** e mostre a saída. Se não rodar, diga
  na mensagem do commit que não foi verificado — foi o que aconteceu no
  `01338cd` e está escrito lá.
- **Nenhum teste pode gravar arquivo dentro do repositório.** Isso já deu
  problema: um teste de exportação despejou PDFs em
  `simulador_operacional/relatorios/` e eles entraram num commit. Use
  `tempfile.TemporaryDirectory()`.

## Fonte da verdade

1. `docs/GUIA_IMPLEMENTACAO.md` — o documento central. Traz a matriz de
   conformidade (seção 4), o backlog priorizado (seção 5), os bloqueadores
   B1–B11 e os desvios deliberados. **Leia antes de decidir escopo.**
2. `_documentação/MD/` — a especificação do Dr. Pio Marinheiro, extraída dos
   `.docx` com tabelas preservadas e as 23 fórmulas que eram imagens já
   transcritas. É a especificação real.
3. `docs/RATIFICACOES_PENDENTES.md` — o que ainda depende de decisão do
   Dr. Pio ou do Rafael, com o que o documento diz e o que o sistema faz.

Na matriz da seção 4, `CONFORME` significa implementado **com teste
passando** — e é esse o estado atual de tudo. Mantenha o critério: não marque
uma linha como conforme sem a suíte verde na mão.

## Quem decide o quê

O Dr. Pio Marinheiro é o Product Owner e autor da especificação. O que ele
definiu tem prioridade sobre o que nos parece melhor. O que ele deixou em
aberto, decidimos nós — e as soluções já criadas para pontos em aberto ficam
como estão, não reabra.

Quando a especificação se contradiz, vale a **versão internamente
consistente** — aquela que reproduz os próprios números declarados. Duas
contradições já estão registradas e **não devem ser "corrigidas" em silêncio**:

- §12.6: a tabela de exemplo não reproduz a fórmula do §12.2 com os pesos do
  §12.4 (o G1 daria 77,9 e a tabela declara 75,35).
- §14.1.3: a tabela de exemplo não reproduz a fórmula do §14.1.1 (declara
  1,038 para R$ 1.000 onde a fórmula dá 1,150, e salta de 1,051 para 1,200
  entre R$ 5.000 e R$ 10.000 — degrau que nenhuma curva logarítmica produz).

Em ambos vale a fórmula, que é a parte normativa.

## Armadilhas já mapeadas — não repita

- **`atendimento_demanda_percent` é `vendidos / ofertados`**, uma métrica de
  oferta. Não é satisfação da demanda e não serve para o eixo SD; é duplicata
  do segundo componente do EO.
- **Duas trilhas de migração.** `app/migrations` é a principal e hoje **não
  aplica limpa** (item `ORION-C-22`); `app/migrations_ci` é a limpa, usada por
  `settings_ci`. Toda migração nova precisa entrar nas duas. `settings_test`
  usa `MIGRATION_MODULES = {'app': None}` e monta as tabelas a partir dos
  modelos, então a suíte passa mesmo com a trilha principal quebrada.
- **`//` em `Decimal` trunca em direção ao zero, não para baixo.** Para teto,
  use `(a / b).to_integral_value(ROUND_CEILING)`.
- **Comentário multilinha em template Django:** `{# #}` é de uma linha só;
  para várias use `{% comment %}`.
- **Gráficos:** a paleta categórica tem 5 posições fixas em `static/css/styles.css`
  (`--o-series-1` a `--o-series-5`). Não cicle com `i % n` e não reutilize as
  cores de status (`--o-ok`, `--o-warn`, `--o-bad`) como série.

## Backlog — o que falta

Prioridade, de cima para baixo:

- `ORION-C-02` — unificar o desconto logístico cruzado; há duas
  implementações divergentes da mesma regra. A de `services/materias_primas.py`
  é a que segue a especificação. **Depende de `C-26`.**
- `ORION-C-26` `BLOQUEADO` — B6 e B7, frete de produto acabado e unidade do
  frete de matéria-prima, seguem sem decisão do Rafael. Não comece trabalho de
  logística antes disso.
- `ORION-C-08` — custo do operador e conversão mês/rodada.
- `ORION-C-10` — documentar ou corrigir a taxa de frete de produto acabado.
- `ORION-C-13` — tela de Encerramento da Rodada (o template
  `financeiro/encerramento.html` já existe, falta view e rota).
- `ORION-C-14` — Relatórios Comparativos (templates em `dashboard/` já existem).
- `ORION-C-16` — Classificação final (template `classificacao.html` já existe).
- `ORION-C-17` — Ranking com destaques da rodada e evolução do grupo.
- `ORION-C-18` — Gerenciamento do jogo: monitorar participação por grupo.
- `ORION-C-19` a `C-22`, `C-25` — dívida e higiene: remover `homeold.html`,
  resolver `GameConfig.capacidade_maquina = 100`, decidir o destino de
  `services/vendas.py` (hoje só usado por teste), consertar a trilha principal
  de migrations e subir a catraca dos gates.

Herdados do `tasks/todo.md`, removido em 08/12/2026 por ser um plano com
todos os itens concluídos. Estes três nunca saíram de aberto:

- **Domínios de e-mail no cadastro** — não há lista de domínios permitidos em
  nenhum documento. O bloqueio automático espera essa lista; hoje o cadastro
  aceita qualquer endereço.
- **Senha do professor e ensaio de ambiente** — a senha é definida pelo
  responsável técnico, e o ensaio de navegador/rede/rodada curta do runbook
  roda antes da presença dos alunos. Teste automatizado não substitui.
- **Escopo posterior** — personalização de máquinas e estoques iniciais, API
  administrativa como alternativa às telas, e teste de carga da turma. O
  cenário aprovado usa os padrões da RN-02 e as telas web.

Dois pontos de análise que estão registrados no guia e continuam abertos:

- **B9** — `RESOLVIDO` em 23/09/2026: o §12 distingue IE (estoque total) de
  EE (estoque operacional); quem colapsava os dois era a implementação. O
  giro segue pesando ~22,5% da nota, por desenho do §12.4.
- **B10** — `ENCERRADO` em 24/09/2026: com a volta à base do §9.1, o limiar de
  1.000 km do DS₃ voltou a discriminar e `DISTANCIA_REGIONAL_KM` retornou ao
  valor do §12.3.4. O problema era da base regional, não do documento.
- **D10** — unidade do frete de MP restaurada para **viagem de caminhão** em
  24/09/2026 (o `619f6ed` de 18/09 tinha feito isso; o `e5adf86` de 19/09
  reverteu para a letra). Motivo: ao pé da letra, o frete de insumo de UMA
  unidade do produto A custava R$ 204.360 contra o capital de R$ 1.000.000 que
  o §5 fixa — o caixa comprava quatro unidades —, e a mesma carga custava
  2.677× mais como MP do que como produto acabado. Os valores do §7.2 ficaram
  intactos; mudou o que eles multiplicam. **Ainda não apresentado ao Dr. Pio.**
- **B12** — escala do eixo SD: o denominador passou da demanda do mercado
  inteiro (198.000/rodada) para a capacidade de venda da planta (5.300) em
  24/09/2026, por decisão do Rafael. Motivo: o mercado do §9.1 é 37× a planta
  do §13.4, então o eixo ficava preso em [0; 2,68] e valia no máximo 0,54 de
  100 — aparecia como **0,0** na tela para todas as equipes. Medida antes de
  decidir, a leitura por "praças-alvo" invertia o incentivo (2.500 vendidas em
  duas praças pequenas = 83,33 contra 3.000 em oito praças = 4,76) e foi
  descartada. A adotada preserva a ordem por unidades vendidas. **Ainda não
  apresentada ao Dr. Pio.**
- **B11** — escala do giro (EE e IE) passou a `100 × CV/(CV+EM)` em
  24/09/2026, por decisão do Rafael. Motivo: como razão crua o indicador não
  tinha teto (chegou a 19.800 na medição) e o caso perfeito — vender todo o
  estoque — caía em divisão por zero e valia 0, fazendo a melhor política de
  estoque terminar em quarto lugar. A nova forma é `100 × g/(g+1)`, preserva
  a ordem entre as equipes e cabe em 0–100. **Ainda não apresentada ao
  Dr. Pio.**

## Perguntas em aberto para o Rafael

Um grupo que não opera na rodada tira DS = 80 e EO = 20, porque "não teve
perdas" e "não comprou longe" são verdade quando não houve operação. É a
fórmula do §12.3 ao pé da letra. Se ele considerar isso exploração indevida,
o caminho é zerar os eixos quando não há atividade. Pergunte antes de mudar.

Da revisão de 07/12/2026, três pontos que o catálogo v2 não resolve e que
estão registrados como pendência, não como suposição:

- **Interação da dosagem inteligente** com a troca rápida e a automação. Hoje
  são independentes — uma reduz insumo, as outras somam minutos — e não se
  multiplicam.
- **Faixa da valorização profissional.** 65% a 80% é exatamente a faixa de
  bônus máximo da curva de carga; a regra premia duas vezes a mesma coisa.
  Pode ser de propósito.
- **Turma em andamento e catálogo v2.** Hoje os dois catálogos convivem: quem
  comprou o antigo mantém a regra antiga. Se o Dr. Pio quiser que a
  reformulação do treinamento alcance quem já tinha o centro antigo, é
  migração de dados — e aí o histórico muda.

## Como trabalhar

Mudanças pequenas e revisáveis. Um item por vez, com teste que falha sem a
correção. Quando encontrar divergência entre código e especificação, registre
no `docs/GUIA_IMPLEMENTACAO.md` em vez de decidir calado — é assim que o
documento continua sendo útil.
