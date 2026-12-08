# Guia de Implementação ORION

Documento único de referência para levar o simulador à conformidade com a
especificação. É a fonte de verdade sobre o que está feito. O `SPRINTS.md`
e o `docs/BACKLOG.md`, que este guia substituiu, foram removidos em
08/12/2026: ficaram com status desatualizados que induziam a erro. Quem
precisar deles encontra-os no histórico do Git.

Última auditoria de prontidão: **2026-09-20** (RN-01/RN-02 e fluxo de primeira turma).
Ver `docs/AUDITORIA_REGRAS_INICIAIS.md` e `docs/BASE_REGIONAL.md` para
evidências e limites desta verificação; as outras seções preservam o histórico.

---

## 1. Por que este documento existe

O `docs/BACKLOG.md` (removido em 08/12/2026, no histórico do Git)
declarava os 14 itens como `CONCLUIDO`. A auditoria de
2026-09-18 conferiu cada regra da especificação contra o código e encontrou
itens marcados como concluídos que estão divergentes, incompletos ou que
quebravam em execução.

A causa não é descuido: o backlog rastreava **entrega de sprint**, não
**conformidade com a especificação**, e nada checava a diferença. Um item
entrava como concluído quando a funcionalidade existia, ainda que a regra
implementada não fosse a do documento.

Este guia corrige isso com um vocabulário de status que distingue os dois
casos:

| Status | Significado |
|---|---|
| `CONFORME` | Implementado e confere com a especificação. Verificado no código. |
| `DIVERGENTE` | Implementado, mas a regra difere da especificação. |
| `AUSENTE` | A especificação exige e não existe no código. |
| `BLOQUEADO` | A especificação se contradiz. Precisa de decisão antes de codar. |
| `NAO_VERIFICADO` | Ainda não auditado. Não presuma nada. |

Regra de ouro: **nada vira `CONFORME` sem o trecho de código e o teste que
provam.** Se não dá para apontar os dois, o status é `NAO_VERIFICADO`.

---

## 2. Fonte da verdade

A especificação está em `_documentação/TXT/` (15 documentos). A versão `.docx`
em `_documentação/DOC/` tem o mesmo conteúdo.

Quando o documento e o código discordam, **o documento vence** — exceto nos
itens da seção 3, onde o próprio documento se contradiz e só o autor da
especificação (Dr. Pio Marinheiro) pode decidir.

---

## 3. Bloqueadores — a especificação se contradiz

Estes cinco pontos impedem "implementar 100% da documentação", porque há duas
versões incompatíveis escritas. Precisam de decisão registrada antes de virar
código.

| # | Tema | Versão A | Versão B | O código faz hoje | Decisão |
|---|---|---|---|---|---|
| B1 | Composição dos produtos | §6.1: A = 120 kg MP1 + 40 MP2 + 60 MP3 + 80 MP4 | §13.2: A = 2 un MP1 + 1 un MP2 | Versão A | **§6.1** (2026-09-18) |
| B2 | Perecibilidade | §6.2: A não perece, B perece em 1 rodada, C não perece | §13.8: todos os produtos valem 2 rodadas | Versão A | **§6.2** — `RATIFICADA` pelo Dr. Pio em 24/09/2026 |
| B3 | Capacidade de máquina | §13.4: 400 min por máquina por rodada | RN-06: turno único de 87 h = 5.220 min | Versão A (400) | **§13.4** (2026-09-18) |
| B4 | Eventos por rodada | §8.2: exatamente 1, probabilidades somam 100% | RN-10: até 2 simultâneos | 1 ou 2 sorteados (30% de chance de dois) + o do moderador, limitado a 2 no total | **RN-10** — ratificada em 14/10/2026: prevalece sobre a frase do §8.2. Probabilidades iguais e cooldown; ver abaixo |
| B5 | Critério de desempate | §12.5: EO → SD → DS → Receita bruta → alfabética | RN-12: lucro acumulado → market share → caixa → penalidades → alfabética | — | **§12.5** — `RATIFICADA` pelo PO em 24/09/2026 |

> **Ratificação de 14/10/2026.** As decisões **B4, B6, B11, B12, D10 e D12**
> foram ratificadas pelo Rafael, como dono do produto junto ao Dr. Pio. Onde
> o texto adiante disser "aguarda ratificação" para um desses códigos, leia
> "ratificada em 14/10/2026". As demais seguem como estão.

### Critério usado nas decisões acima

Política do dono do projeto, 2026-09-18: **a documentação decide**. Onde há
duas versões escritas, vale a que é internamente consistente com o resto da
própria documentação. As evidências:

- **B1** — a composição em kg do §6.1 reproduz na vírgula os custos que o
  próprio §6.1 declara (A R$ 2.260,00 · B R$ 2.840,00 · C R$ 3.730,00). O
  §13.2 não tem tabela de custo que o sustente.
- **B2** — mesmo documento verificado em B1, e dá papéis distintos aos
  produtos: B exige produção sob demanda, A e C permitem estoque.
- **B3** — 400 min reproduzem exatamente as capacidades declaradas no §13.5
  (3.000 / 1.500 / 800 unidades). O RN-06 daria 13x mais e contradiria a
  tabela do próprio documento 13.
- **B4** — as probabilidades do §8.4 somam 100%, o que só fecha com sorteio
  único. "Até 2" exige outro modelo probabilístico.
- **B5** — **confiança baixa.** O único apoio é o documento 12 ser um dos dois
  únicos marcados "Pronto" no nome do arquivo; não há verificação aritmética.
  Reverter é barato se o autor da especificação decidir diferente.

### Extração legível da especificação

`_documentação/MD/` traz os 15 documentos reextraídos do `.docx` por script,
com as tabelas preservadas como tabelas — no `.txt` elas viravam texto
corrido ilegível (`CritérioSiglaPeso (P)Eficiência OperacionalEO0,30...`).

**23 imagens coladas** foram lidas e transcritas nos arquivos: as 11 fórmulas
do §12, o fator de marketing do §14, o DER do §4 e os mockups do §10. A fonte
de verdade continua sendo o `.docx`; a extração existe para o conteúdo ser
pesquisável e versionado.

Os mockups do §10 ficam como registro, não como direção de interface — a
decisão do dono do projeto é manter o layout atual.

Fora do §12, a recuperação trouxe uma fórmula que estava perdida:

```
Mc = 1 + 0,20 · ln(1 + Ic) / ln(1 + 10000)          §14.1.1
```

Esse é o fator de marketing do `ORION-C-06`, hoje implementado como modelo
linear. **Atenção:** a tabela de exemplo do próprio §14.1.3 não bate com a
fórmula — ela mostra Mc = 1,038 para Ic = 1.000, enquanto a fórmula dá 1,150.
Os valores intermediários da tabela seguem outra regra e só o teto de 20%
coincide. Vale conferir qual das duas vale antes de implementar.

### Fórmulas do §12, recuperadas das imagens do .docx

As fórmulas de classificação **não existem como texto em lugar nenhum**: no
`.docx` elas são 11 imagens PNG coladas, e por isso sumiram na conversão
para `.txt`, deixando linhas em branco onde deveriam estar. Foram lidas das
imagens e transcritas aqui, para não dependerem mais de abrir o Word.

```
Pontuação Total (%) = (EO × P₁) + (DF × P₂) + (EE × P₃) + (SD × P₄) + (DS × P₅)

EO = (Produção Líquida / Capacidade Utilizada) × F₁
   + (Produtos Vendidos / Produtos Disponíveis) × F₂
   + (1 − Perdas Totais / (MP + Produtos)) × F₃          F₁=0,4 F₂=0,4 F₃=0,2

DF = (IL × W₁) + (IR × W₂) + (IE × W₃)                    W₁=0,4 W₂=0,3 W₃=0,3
  IL = (Lucro Líquido / Receita Bruta) × 100
  IR = (Lucro Líquido / Ativos Totais Médios) × 100
  IE = (Custo das Vendas / Estoque Médio) × 100

EE = (Custo das Vendas / Estoque Médio Operacional) × 100
     Estoque Médio = (Estoque Inicial + Estoque Final) / 2

SD = (Σ vendidas / Σ demandas máximas) × 100   definida pelo PO, ver B8

DS = (DS₁ × S₁) + (DS₂ × S₂) + (DS₃ × S₃)                 S₁=0,5 S₂=0,3 S₃=0,2
  DS₁ = 1 − (Perdas Totais / (MP + Produtos))
  DS₂ = 1 − (Distância Média das Compras / Distância Máxima Teórica)
  DS₃ = (Produtos Enviados para praças ≤ 1.000 km) / Total Enviado
```

Pesos por eixo (§12.4): EO 0,30 · DF 0,25 · EE 0,15 · SD 0,20 · DS 0,10.

#### Problemas que a leitura das fórmulas revelou

- **B8 · SD não tinha fórmula no documento. `RESOLVIDO` em 23/09/2026 pelo
  Product Owner — ver a seção B8 adiante.**
  "Satisfação da Demanda" aparece **4 vezes em toda a especificação de 15
  documentos**, todas no doc 12, e todas são menção — nunca definição: a lista
  de eixos (§12.2), o título da seção (§12.3.4), a tabela de pesos (§12.4) e o
  desempate (§12.5). Não existe `12.3.5` em documento nenhum, nenhum outro
  documento cobre, e o `.docx` não tem notas de rodapé, comentários, caixas de
  texto nem alterações controladas — o corpo do documento é tudo o que há. A seção §12.3.4 se chama "Satisfação da
  Demanda (SD)", mas o corpo dela define **DS** (Sustentabilidade): a fórmula
  é `DS = (DS₁×S₁)+(DS₂×S₂)+(DS₃×S₃)` e os subcomponentes são redução de
  perdas, proximidade logística das compras e foco regional das entregas —
  todos indicadores ambientais, nenhum de atendimento de demanda. Parece erro
  de edição: o conteúdo de um §12.3.5 (Sustentabilidade) que nunca existiu
  foi colado dentro do §12.3.4. **Resultado: o eixo SD, que vale 0,20 — o
  segundo maior peso —, não tem definição.** Precisa ser criado.
- **B9 · EE contado duas vezes — `RESOLVIDO` (2026-09-23), era defeito nosso.**
  A leitura anterior ("a especificação conta o giro duas vezes") estava errada.
  O §12.3.2 nomeia `IE` de **Eficiência de Estoques (financeira)** sobre
  "Estoque Médio"; o §12.3.3 define `EE` como **eficiência logística
  operacional** sobre "Estoque Médio **Operacional**". São dois denominadores
  distintos, nomeados de propósito. Quem colapsou os dois num valor só foi a
  implementação, e aí o EE virou clone do IE — 24% da nota medindo a mesma
  coisa.
  Critério adotado: `IE` sobre o estoque total (MP + acabado, o ativo de
  estoque) e `EE` sobre o acabado, que é o que gira na operação comercial. O
  §7.4 e o §13.8 já tratam os dois estoques como coisas distintas, com custo de
  armazenagem próprio para cada um. `ConsolidadoRodadaGrupo` passa a guardar os
  dois valores, porque a média do §12.3.3 precisa da rodada anterior.
- **B10 · O limiar de 1.000 km em DS₃ — `ENCERRADO` em 24/09/2026.** O limiar
  tinha perdido sentido porque a base regional (D9.2) punha a praça mais
  distante a 437 km: todas cumpriam o critério e DS₃ virava constante 1. Com a
  reversão para o §9.1, São Paulo (2.896 km) e Porto Alegre (4.034 km) ficam
  fora e Recife (290 km) e Fortaleza (527 km) dentro — o subindicador volta a
  discriminar, e o parâmetro voltou ao valor do §12.3.4. O problema era da
  base, não do documento.
- **EE ia além de 100 — corrigido em 24/09/2026 (B11).** Como razão de giro
  crua, passava de 100 com facilidade e chegou a 19.800 na medição. Hoje é a
  mesma razão expressa como percentual do fluxo, `100 × g/(g+1)`, que preserva
  a ordem entre as equipes e cabe em 0–100 como os outros quatro eixos.

### B8 · Fórmula de SD — `RATIFICADA` pelo Product Owner em 23/09/2026

> **Atualização de 24/09/2026:** o denominador desta fórmula foi trocado pela
> capacidade de venda da planta. O motivo, a medição e o que ficou intacto
> estão em **B12**, adiante. O numerador (vendidas, não entregues) e o
> cálculo em tempo de execução continuam como ratificados aqui.

O §12.3.4 traz **título e glosa do SD sobre a fórmula do DS**. Verificado na
imagem original (`word/media/image8.png`), não na conversão: a transcrição em
Markdown é fiel, o erro é de edição do documento. Como não existe §12.3.5, a
leitura coerente é que ali deveriam ser duas seções — a que sobrou é a do DS,
e a do SD se perdeu.

Confirmado pela própria tabela do §12.6, que dá valores **diferentes** para os
dois eixos (G1: SD 85, DS 92; G3 chega a inverter, SD 82 contra DS 75). Se
compartilhassem fórmula, as colunas seriam idênticas.

**A fórmula, definida pelo Dr. Pio:**

```
SD Local  = (Unidades vendidas na praça / Demanda máxima da praça) × 100
SD Global = (Σ unidades vendidas / Σ demandas máximas) × 100
```

somando os pares cidade × produto. A **SD Global** é a que pontua; a **SD
Local** alimenta o mapa de calor do painel, como apoio à decisão.

**Três pontos decididos junto com ele, e o porquê:**

| Ponto | Decisão | Razão |
|---|---|---|
| Vendidas ou entregues | **Vendidas** | O §9.2 limita a absorção à demanda. Com "entregues", despejar 5.000 numa praça de demanda 1.000 daria SD = 500%. E `entregue/disponível` já é o segundo termo do EO. |
| Denominador | **Todas as praças** | Quem opera concentrado não passa da fatia da sua cidade. A cobertura entra embutida, sem o segundo termo artificial que a fórmula anterior precisava. |
| Valor do denominador | **Calculado** | A proposta original trazia 64.000 fixo. A soma do §9.1 dá 66.000, e é *por produto* — com três produtos, 198.000. Na base regional, outro número. Fixo quebraria em silêncio. |

**Teto em 100:** marketing (§14.1) e o evento de boom (§8.4) elevam a demanda
no momento da venda, e o denominador aqui é a demanda catalogada. Sem o teto,
o eixo passaria de 100 por efeito de outro módulo.

**O que saiu:** a fórmula anterior (`profundidade × 0,6 + cobertura × 0,4`)
era invenção do projeto. O termo de cobertura dava **+40 pontos fixos** a quem
atendesse uma praça de uma praça ativa — bônus artificial que mascarava o
comportamento real dos outros eixos.

**Efeito colateral registrado:** com o bônus fora, o cenário de
`test_fechamento_distribui_demanda_por_preco` inverteu. O grupo que vendeu
mais (67 contra 33) vence em EO e SD, mas perde no DF, porque tem meio milhão
de caixa parado e o IR (ROA) do §12.3.2 pune ativo ocioso. É a fórmula do
documento funcionando; o teste deixou de comparar a pontuação total e passou a
comparar eixo a eixo.

**Atenção:** o campo `atendimento_demanda_percent` **não serve** para SD. Ele
calcula `vendidos / ofertados` — métrica de oferta, não de demanda, e
duplicata do segundo componente de EO. O nome engana.

### Critérios de desempate: existem, e são dois

A documentação **já traz** critérios, em dois lugares, ambos dizendo valer
para "empate na pontuação final":

| §12.5 (doc "Pronto") | RN-12 (doc "Semi-Pronto") |
|---|---|
| 1. Maior Eficiência Operacional | 1. Maior lucro acumulado |
| 2. Maior Satisfação da Demanda | 2. Maior market share médio |
| 3. Maior Desempenho em Sustentabilidade | 3. Maior saldo de caixa no fim |
| 4. Maior Receita Bruta | 4. Menor número de penalidades |
| 5. Ordem alfabética | 5. Ordem alfabética |

Decisão B5 mantida no **§12.5**, agora com três apoios em vez de um:

1. o documento 12 é um dos dois únicos marcados "Pronto" no nome do arquivo;
2. o §12.5 desempata pelos mesmos eixos que compõem a nota — quando a soma
   ponderada empata, vence quem foi melhor no eixo de maior prioridade. O
   RN-12 desempata por métricas que não entram na nota;
3. com a fórmula de DS recuperada, o critério 3 do §12.5 deixou de ser
   inimplementável.

O critério 2 do §12.5 depende de SD, que ganhou fórmula em 23/09/2026 (B8).
O desempate roda agora do critério 1 ao 5, sem pular nenhum.

**Ratificado pelo Product Owner em 24/09/2026**, com um quarto apoio que só
apareceu na verificação pedida por ele: as duas regras usam o saldo de caixa
com **sinais opostos**. O RN-12 desempata *a favor* de quem tem mais caixa; o
IR do §12.3.2 (`ativos_medios = saldo de caixa + estoque médio`, no
denominador do ROA) trata caixa parado como ativo improdutivo e **reduz** o
DF. Adotar o RN-12 premiaria na mesma tela o que a fórmula penaliza.

A verificação também mostrou onde cada métrica do RN-12 já vive:

| Métrica do RN-12 | Dentro de alguma fórmula do §12? |
|---|---|
| Lucro acumulado | Sim — IL (`lucro ÷ receita`) e IR (`lucro ÷ ativos médios`). Como **razão**, não valor absoluto |
| Saldo de caixa | Sim, **invertido** — denominador do IR |
| Market share médio | **Não** — o SD mede cobertura da demanda catalogada, não fatia sobre as vendas dos concorrentes |
| Penalidades | Indireto — entram no lucro como custo |

`services/classificacao.py` continha `calcular_ranking()`, que implementava a
lista do RN-12 (lucro acumulado → market share médio → caixa → penalidades) e
estava órfã desde que o §12 foi implementado por cima: nenhuma view, url ou
template a chamava, só o próprio teste. Removida em 24/09/2026 junto da
ratificação — código morto que implementa a regra perdedora acaba religado por
engano.

### B6 · Tabelas de exemplo do §12.6 e do §14.1.3 — `ILUSTRATIVAS`, ratificado em 24/09/2026

**Os valores das duas tabelas são exemplos, não resultados reais.** Não foram
calculados pelas fórmulas que ilustram e não devem ser usados como gabarito,
em sala ou em teste. Vale a fórmula; a tabela serve só para mostrar o formato
da saída.

Verificação feita sobre as imagens originais em `word/media/`, não sobre a
conversão:

**§12.2** (`doc 12, image1.png`) — `Pontuação Total (%) = (EO × P₁) + (DF × P₂)
+ (EE × P₃) + (SD × P₄) + (DS × P₅)`. Soma ponderada simples: sem
normalização, sem teto, sem raiz.

| Grupo | Pela fórmula, com os pesos do §12.4 | §12.6 declara | Diferença |
|---|---|---|---|
| G1 | 77,90 | 75,35 | −2,55 |
| G2 | 74,90 | 72,55 | −2,35 |
| G3 | 74,75 | 73,60 | −1,15 |

Não é peso trocado: varridas as 1.001 combinações de cinco pesos múltiplos de
0,05 que somam 1, **nenhuma** reproduz as três linhas com tolerância de 0,1.

**§14.1.1** (`doc 14, image1.png`) — `Mc = 1 + 0,20 · ln(1+Ic) / ln(1+10000)`.

| Investimento | Mc pela fórmula | §14.1.3 declara |
|---|---|---|
| R$ 0 | 1,000 | 1,000 ✓ |
| R$ 1.000 | 1,150 | 1,038 |
| R$ 2.500 | 1,170 | 1,043 |
| R$ 5.000 | 1,185 | 1,051 |
| R$ 10.000 | 1,200 | 1,200 ✓ |

Aqui a coluna `ln(1+Ic)` da tabela está **inteiramente correta** (6,91 · 7,82 ·
8,52 · 9,21) e os dois extremos do Mc batem — só os três valores do meio não
derivam da conta. E a tabela é implausível contra si mesma: salta de 1,051 em
R$ 5.000 para 1,200 em R$ 10.000, degrau que nenhuma curva logarítmica produz.

A lição que a fórmula ensina e a tabela esconde: **os primeiros mil reais já
entregam três quartos do ganho máximo** — retorno marginal decrescente.

### B2 · Validade do produto B — `RATIFICADA` pelo Dr. Pio em 24/09/2026

**"B produzido e enviado na mesma rodada. O que ficar para ser enviado depois
vira perda."** Perda **total**: sem venda com desconto, sem reembolso.

É o que o §6.2 já dizia por escrito, na segunda frase que a implementação não
seguia: *"Unidades não comercializadas até o encerramento da rodada são
descartadas automaticamente."*

A decisão B2 estava registrada desde 18/09, mas o código entregava o número do
documento perdedor. A condição era `rodada >= rodada_entrada + validade` com
`validade_rodadas = 1`, o que dava ao B uma rodada de sobrevida — produzido em
N, ainda vendável em N+1. **Duas rodadas de vida é exatamente o §13.8.**

Com isso o B aceitava produção antecipada e virava "um A com prazo", esvaziando
a própria identidade que o §6.2 lhe dá: *"Exige precisão na produção sob
demanda e sincronização com a logística de vendas"*, em oposição ao A,
*"recomendado para estratégias de produção antecipada e venda futura"*. O §6.4
reforça, ao isentar os perecíveis de custo de armazenagem — o B não foi
desenhado para ser armazenado.

`validade_rodadas` passou a contar **a própria rodada de produção**: 1 = morre
no fechamento em que nasceu, 2 = sobrevive à rodada seguinte. A regra mora em
`services.perecibilidade.lote_vencido`, único lugar; o fechamento e o aviso de
tela chamam de lá. Antes eram duas cópias da mesma condição.

**Consequência tratada em 24/09/2026:** o painel de aviso de vencimento
deixou de ter alcance, porque estoque de perecível não atravessa mais rodadas.
Foi substituído pelo aviso de **risco de perda de estoque**, descrito abaixo.

### D10 · Avisos não tutelam o aluno — política de 24/09/2026

Rafael, 24/09/2026: **"O que não acontece na vida real, eles como gestores
devem conhecer os produtos, suas características, e efeitos das escolhas."**

O ORION é instrumento de avaliação, não tutor. Não se cria aviso que antecipe
ao aluno a consequência da decisão dele. **Alerta exigido pela especificação
continua** — o RN-05 pede "alerta ao CEO" ao aparar compra acima do teto, e
erros de submissão seguem sendo informados.

O aviso do painel que somava a perda, nomeava o produto e mandava distribuir
foi removido. No lugar, `risco_de_perda_de_estoque` declara um estado e nada
mais: **"Risco de perda de estoque."** Sem quantidade, sem produto, sem
sugestão. Acende quando estoque atual mais produção planejada de perecível
supera o que foi destinado a envio na rodada.

A contrapartida é tornar a regra **legível**: as características dos produtos
(§6.1, §6.2, §13.3) passaram a ser documentadas na tela de Ajuda, lidas do
banco para acompanharem os preços parametrizáveis do §6.1. Antes, a única
menção a perecibilidade em toda a interface vivia dentro do aviso removido —
ou seja, só alcançava quem já estava prestes a perder o lote.

**Não existe capacidade máxima de estoque.** O RN-07 é explícito: "não existem
limites mínimos ou máximos de estoque predefinidos". O freio é financeiro (2%
de armazenagem, §6.4 e §7.4), não físico. Qualquer aviso de "estoque acima da
capacidade" seria regra inventada contra o RN-07.

### B11 · Escala do giro de estoque (EE e IE) — decidida pelo Rafael em 24/09/2026

**Por que mudamos.** O §12.3.3 quer premiar quem **gira** estoque. Escrito
como razão crua, ele premiava quem **quase não tinha** estoque — e as duas
coisas não são a mesma. Como o estoque médio aparece sozinho no denominador,
quanto menor ele fica, mais o indicador dispara, sem limite: na medição o EE
chegou a **19.800** para uma equipe que deixou **uma unidade** na prateleira,
enquanto um eixo normal entrega no máximo 100. Pior, o caso perfeito — vender
todo o estoque — caía em divisão por zero e valia **0**, de modo que a
política que o próprio §12.3.3 declara incentivar, *"enxuta e ágil"*,
terminava em quarto lugar na classificação. Com 22,5% da nota nesse giro
(EE mais o IE dentro do DF), isso não era detalhe de escala: era a
classificação medindo quanto sobrou na prateleira em vez de quanto girou.

Nenhum dos 16 documentos define teto para o indicador nem o que fazer quando
o estoque médio é zero — não havia regra a contrariar, havia lacuna a
preencher. A forma adotada preenche as duas de uma vez, sem constante
inventada e sem caso especial, e **sem alterar a ordem** que a fórmula do
documento produz.

**Decisão do dono do projeto, tomada sem revisão do Dr. Pio.** Fica anotado
aqui porque a política desta seção é que mudança na régua dele não é
definitiva até ele ratificar — e esta ainda não foi apresentada a ele.

**O que mudou.** `eficiencia_estoques`, que serve ao IE do §12.3.2 e ao EE do
§12.3.3:

```
antes:  EE = 100 × CV ÷ Estoque Médio
agora:  EE = 100 × CV ÷ (CV + Estoque Médio)
```

**Por que não é fórmula nova.** Chamando `g = CV/EM` — o giro que o §12.3.3
define —, a expressão nova é `100 × g/(g+1)`, transformação estritamente
crescente. **A ordem entre as equipes é idêntica** à que a fórmula do
documento produz; muda só a escala, de `[0, ∞)` para `[0, 100]`, que é a dos
outros quatro eixos do §12.2.

**Verificação documental.** Varredura nos 16 documentos por teto de indicador,
limite, máximo, saturação, normalização, giro, estoque médio e divisão por
zero. Achado único: `Estoque Médio = (Estoque Inicial + Estoque Final) / 2`.
**Nenhum documento define teto para o giro nem o caso do denominador zero.**

**Medição que motivou a decisão** — oito rodadas, seis políticas de estoque,
fechamento real, 42 observações por fórmula:

| | Antes | Depois |
|---|---|---|
| Dentro de 0–100 | 16 | **42** |
| Acima de 100 | 19 | 0 |
| Zero com venda registrada | 7 | 0 |
| EE máximo observado | 19.800,0 | 100,0 |

Classificação final somando as sete rodadas:

| | Antes | | Depois | |
|---|---|---|---|---|
| 1º | Sobra 1 un | 7.817,9 | **Vende tudo** | −724,1 |
| 2º | Sobra 5 un | 750,9 | Sobra 1 un | −740,1 |
| 3º | Sobra 20 un | −803,7 | Sobra 5 un | −786,8 |
| 4º | **Vende tudo** | **−881,7** | Sobra 20 un | −1.064,6 |
| 5º | Sobra 50 un | −1.898,8 | Sobra 50 un | −1.940,9 |
| 6º | Sobra 90 un | −10.805,5 | Sobra 90 un | −10.806,6 |

A equipe que vendeu todo o estoque — a política que o §12.3.3 declara
incentivar, *"enxuta e ágil"* — terminava em **quarto lugar**, porque estoque
médio zero caía em `_razao(x, 0) = 0`. Depois da mudança a classificação
segue exatamente a qualidade da decisão de estoque, sem nenhuma inversão.

(Os placares negativos vêm do cenário da medição, que manda produto A para São
Paulo e Rio a R$ 4.000 e afunda na conta de frete do §9.2a. O piso desloca
todas as linhas igualmente; a comparação entre equipes e entre fórmulas não é
afetada.)

**Efeitos colaterais.** Estoque médio zero com venda passa a valer 100 por
construção, sem regra à parte. Sem venda continua valendo 0 — não houve
operação a medir. O `limitar()` do fechamento permanece: o DF ainda pode
disparar por IL e IR, que são razões sobre receita e ativos.

**O que fica pendente com o Dr. Pio:** apresentar esta decisão. Os valores
102–110 da tabela do §12.6 tornam-se inalcançáveis — o que é consistente com a
ratificação de que aquela tabela é ilustrativa (B6), mas ele ainda não viu.

### B12 · Escala do eixo SD — decidida pelo Rafael em 24/09/2026

**Por que mudamos.** O mercado do §9.1 soma **198.000 unidades por rodada**
(66.000 por produto × 3 produtos) e a planta do §13.4 produz **5.300**
(3.000 A + 1.500 B + 800 C). O denominador do SD era 37 vezes maior que o
numerador máximo que uma equipe pode alcançar, então o eixo ficava preso na
faixa **[0; 2,68]** — [0; 4,02] mesmo com a expansão máxima do §14.2.1. Com
peso 0,20, contribuía no máximo **0,54 ponto de 100**, num placar em que o EO
sozinho vale 30. Na tela, seis equipes apareciam com **SD 0,0**.

E havia um efeito pior que a escala: sendo o denominador uma **constante**, o
SD ordenava por unidades vendidas e nada mais. Três estratégias comerciais
opostas que venderam 3.000 unidades empatavam em 1,52 — o eixo não distinguia
atender oito praças de despejar tudo em uma.

**O que mudou.**

```
antes:  SD = 100 × vendidas ÷ demanda máxima de todas as praças (198.000)
agora:  SD = 100 × vendidas ÷ capacidade de venda da planta (§13.5), teto 100
```

**A leitura testada e recusada.** O §12.3.4 diz "grau de atendimento ao mercado
nas **praças-alvo**", o que sugere usar a demanda das praças atendidas. Medido
com o fechamento real, seis estratégias de distribuição:

| Estratégia | Vendidas | SD antes | SD por praças-alvo | SD adotado |
|---|---|---|---|---|
| Três praças médias | 3.000 | 1,52 | 25,00 | **56,60** |
| Só São Paulo | 3.000 | 1,52 | 11,11 | **56,60** |
| Espalhado (8 praças) | 3.000 | 1,52 | **4,76** | **56,60** |
| Duas praças pequenas | 2.500 | 1,26 | **83,33** | 47,17 |
| Só Aracaju | 500 | 0,25 | 50,00 | 9,43 |
| Tímido (200 un) | 200 | 0,10 | 5,00 | 3,77 |

Por praças-alvo, quem vendeu **2.500** tira 83,33 e quem vendeu **3.000** em
oito praças tira 4,76: **o incentivo inverte** e premia mirar pequeno. É o
risco que o Product Owner nomeou ao escolher o denominador global no B8, e a
medição o confirmou. Descartada.

**Por que a capacidade serve.** `vendidas ÷ capacidade` é uma transformação
**linear crescente** de `vendidas` — preserva exatamente a ordem que a fórmula
ratificada produz, e muda só a escala para a faixa 0–100 dos outros quatro
eixos. É o mesmo critério do B11. A capacidade vem do §13.5 e já desconta a
máquina sem os dois operadores do §14.2.3.

**O que ficou intacto do B8:** vendidas (não entregues) no numerador, e
denominador calculado, nunca digitado.

**Correlação declarada.** O EO já olha produção÷capacidade e vendidos÷enviados;
o SD passa a olhar vendidos÷capacidade, o que os aproxima. Não são a mesma
medida — o EO mede disciplina de despacho, o SD mede quanto do potencial da
fábrica virou venda —, mas andam juntos. O §12 já tem sobreposições assim (o IE
dentro do DF e o EE; as perdas no EO₃ e no DS₁).

**Decisão do dono do projeto, sem revisão do Dr. Pio.** Fica anotado porque a
política desta seção é que mudança na régua dele não é definitiva até ele
ratificar. O SD é o caso de maior latitude entre todos: o B8 registra que **a
fórmula não existe em nenhum dos 15 documentos** — ela foi definida em conversa
em 23/09/2026.

### D10 · Unidade do frete de matéria-prima — restaurado em 24/09/2026

**O projeto já tinha resolvido isso, e desfez.** Em 18/09 o commit `619f6ed`
trocou a unidade do frete de MP de quilo para **viagem de caminhão**, mantendo
R$ 1,50 e R$ 0,50 exatamente como o §7.2 os escreve. Em 19/09 o `e5adf86`
reverteu para a letra, com a justificativa "o §7.2 prevalece" — e foi essa
reversão que ficou registrada aqui como D10.

**Por que a letra não se sustenta.** O §7.2 diz "R$ 1,50 por quilômetro
rodado, multiplicado pela quantidade adquirida (em kg)", e o exemplo do §7.2.1
mostra aonde isso leva: 500 kg de MP3, que valem R$ 4.000, geram **R$ 750.000**
de frete — 188 vezes a carga. Medido no ORION:

| | |
|---|---|
| Custo da MP de uma unidade do produto A (§6.1) | R$ 2.260 |
| Frete dessa MP pela letra do §7.2 | **R$ 204.360** |
| Capital inicial fixado no §5 | R$ 1.000.000 |
| **Unidades que o capital comprava** | **4** |

E a mesma carga na mesma estrada custava **2.677 vezes mais** como MP do que
como produto acabado (12 t até Recife: R$ 5.220.000 contra R$ 1.950), porque o
§9.2a é omisso em valores e ali o ORION já cobrava por viagem. A assimetria era
resíduo da reversão, não desenho.

**O que a documentação diz sobre o resto.** O §5 fixa o capital em R$ 1.000.000;
o §6.1, o custo de produção em R$ 2.260/unidade; o §14.2.4, a máquina em
R$ 8.000; o §14.3, o operador em R$ 1.800; o §14.1.1, o teto do marketing em
R$ 10.000. Nenhum documento fixa preço de venda. Todos os valores do jogo vivem
entre R$ 1.800 e R$ 10.000 — **um único item estava três ordens de grandeza
acima**, e era ele que zerava o caixa antes da segunda rodada.

**O que mudou.** Só a unidade que os valores multiplicam:

```
antes:  frete = R$ 1,50 × km × kg adquirido
agora:  frete = R$ 1,50 × km × viagens de caminhão de 12.000 kg
```

O desconto do §7.2.1 é frete de **retorno** — as viagens que levaram produto
àquela cidade voltam carregadas com a MP em vez de voltarem vazias, limitado
pelas viagens de produto que de fato existiram. É o que ele sempre foi
fisicamente, e agora a medida é peso remetido, não unidades: uma unidade de A
pesa 300 kg e uma de C, 650 (§6.1).

**O que o modelo ensina.** O caminhão é indivisível: 12.001 kg custam duas
viagens, o mesmo que 24.000 kg. Consolidar pedido muda o custo por quilo em 24
vezes; pedir um quilo além do caminhão dobra a conta. A ocupação volta no
resultado para o aluno ver quanto de caminhão vazio pagou.

**Verificado no cenário**, turma de seis equipes com o capital do §5 e três
rodadas fechadas:

| | Antes (letra do §7.2) | Depois |
|---|---|---|
| DF das equipes | −236 a −632 | **55,1 a 64,2** |
| Pontuação | −10 a −115 | **55,3 a 61,0** |
| Lucro da rodada | negativo em todas | **R$ 534 mil a R$ 1,6 milhão** |

**Decisão do dono do projeto, sem revisão do Dr. Pio.** Diferente do B12, aqui
o documento traz texto **e** exemplo numérico: a mudança se afasta da letra e
preserva os valores. Fica anotado para ele ratificar.

### Telas do professor e do fechamento — revistas em 25/09/2026

Nenhuma regra mudou; as três correções abaixo são de leitura de tela.

**A rodada de prazo vencido sumia do gerenciamento.** A tela filtrava por
`fim > agora`, e quem fecha a rodada é o serviço automático do §11.1. No
instante do prazo a rodada saía da tela: com o serviço parado, o professor
lia "nenhuma rodada aberta" e não havia sinal algum de que o prazo tinha
vencido sem processamento. Agora ela permanece, marcada como aguardando
fechamento.

**A tela de execuções de jobs ficava inutilizável em aula.** Na turma o
`fechar_rodadas` roda de segundo em segundo para cumprir o "momento exato
do prazo-limite" do §11.1, e gravava um `ExecucaoJob` por chamada. A tela
mostra as 200 últimas: em três minutos nenhum fechamento de verdade cabia
mais na lista. O comando passou a registrar execução só quando há rodada
para fechar.

**O encerramento mostrava só quatro números.** O §11 faz dessa tela o
momento em que o grupo descobre o resultado, e o §11.3.e diz que o
fechamento também gera indicadores e ranking. A tela passou a trazer
posição e pontuação da rodada, o evento sorteado (§8.4), a composição dos
custos — perdas por perecibilidade e a penalidade do §11.2 — e as vendas
contra o ofertado. Rodada sem operação segue a regra do ranking: sem
posição, com a explicação do §7.3.

### "Regra de eventos" era um controle inerte — removido em 25/09/2026

O §10.3 pede "Configuração de eventos aleatórios" na tela de configurações.
O que existia era um campo JSON livre (`GameConfig.regra_eventos`) que o
professor preenchia e que **nenhuma regra lia**: o sorteio do §8.2 usa
`Evento.probabilidade`, semeado com os pesos do §8.4. Escrever qualquer
coisa ali não mudava nada no jogo.

Decisão do Rafael em 25/09/2026: o formato não era utilizável por um
professor, e o controle de eventos passa a ser **o evento manual na abertura
da rodada** (pendente de implementação, ver backlog). O campo saiu da
configuração, do assistente e do serializer; a coluna fica no banco marcada
como legada até a próxima limpeza de esquema.

### A compra aceitava qualquer praça como fornecedora — 14/10/2026

Encontrado ao melhorar a Ajuda, não procurando por ele.

O §7.1 lista os fornecedores de cada matéria-prima e diz que "a escolha do
fornecedor será realizada no momento da compra, **influenciando diretamente
o custo logístico** da operação":

| MP | Preço/kg | Fornecedores |
|---|---|---|
| MP1 | R$ 3,00 | Fortaleza (527 km), Maceió (542 km) |
| MP2 | R$ 5,50 | Recife (290 km), Porto Alegre (4.034 km) |
| MP3 | R$ 8,00 | Rio (2.588 km), Aracaju (782 km), Belém (1.952 km) |
| MP4 | R$ 15,00 | São Paulo (2.896 km), João Pessoa (181 km), Goiânia (1.949 km) |

`CompraMateriaPrimaForm.cidade_fornecedora` aceitava **qualquer** praça com
demanda. O efeito não é cosmético: como o frete de MP é R$ 1,50 por km por
kg, a compra ótima passava a ser trazer **as quatro matérias-primas de João
Pessoa**, a praça mais próxima a 181 km. Ninguém compraria MP1 em Fortaleza
nem MP3 em Aracaju, e a decisão de suprimento que o §7.1 desenhou
simplesmente não existia.

`MateriaPrima.fornecedores` passou a existir, o seed popula pelo §7.1 e o
formulário recusa o par inválido dizendo onde comprar — recusar sem indicar
a alternativa travaria o aluno no meio da rodada. Matéria-prima sem vínculo
cadastrado continua aceitando qualquer praça, para base antiga não bloquear
a turma.

### A suíte levava 22 minutos por causa do hash de senha — 04/11/2026

556 testes em **21min52s**. Medido antes de supor: `settings_test.py` só
desligava as migrações, e não trocava o algoritmo de hash de senha.

O PBKDF2 do Django faz 600 mil iterações **de propósito** — é o que torna
caro atacar um hash vazado. Em produção isso é a defesa; na suíte é tempo
parado, porque nenhum teste prova a força do hash: eles provam regra de
negócio. Com cerca de 150 criações de usuário, quase todas em `setUp` e
portanto repetidas a cada método, era o maior custo isolado.

Medição controlada em dois módulos, só trocando o hasher:

| | Tempo |
|---|---|
| Antes | 98,8 s |
| Depois | 7,1 s |

Na suíte inteira, com os mesmos 556 testes e todos passando:

| | Tempo |
|---|---|
| Antes | 21 min 52 s |
| Depois | **3 min 07 s** |

O `MD5PasswordHasher` fica **apenas** em `settings_test.py`, com aviso no
arquivo. Em `settings.py` ele seria uma falha de segurança real.

Entrou junto `logging.disable(logging.CRITICAL)`: log de teste não é lido
por ninguém e ainda assim era formatado e escrito.

Não medi `--parallel`; pode dar outro ganho, mas três minutos já tira a
suíte do caminho.

### Auditoria de layout das telas do game master — 04/11/2026

Pedido para aplicar às telas do professor as mesmas melhorias da Ajuda.
Medi todas antes de mexer, e **o problema da Ajuda não existe em nenhuma
delas**: nenhuma usa `o-grid`, todas já são coluna única, e o gerenciamento
já mostra a submissão como barra de progresso.

Fica registrado para não ser "melhorado" de novo sem motivo:

| Tela | Estado |
|---|---|
| Gerenciamento | coluna única, barra de progresso por turma — ok |
| Abrir rodada | formulário curto — ok |
| Grupos | duas tabelas por turma — ok |
| Jobs | tabela única — ok |
| Parâmetros | 5 seções, 2,1 telas de altura — curta demais para sumário |
| Ranking / Classificação | tabela + gráfico de linha — ok |

**O que de fato transferiu da Ajuda** foi o componente de célula com barra,
e só para a tabela de participação do §15.4.c: participação e consistência
são percentuais comparados entre equipes, e em texto puro leem-se uma linha
de cada vez. Com a barra, a equipe destoante salta.

O componente foi generalizado de `.o-dist-km` para `.o-cel-barra`, com um
parcial próprio, em vez de ganhar uma terceira cópia.

**Onde o padrão NÃO transfere, e por quê.** A pontuação do ranking parecia o
caso óbvio, mas os valores reais da Turma 2026.2 vão de **−38,55 a 67,81**:
uma barra de largura simples renderiza zero para os negativos, e zero se lê
como "nulo", não como "negativo". Seria dado deturpado. Uma barra divergente
resolveria, mas o ranking já traz o gráfico de linha logo abaixo, que
compara melhor ao longo das rodadas — a barra só duplicaria a informação.

### Layout da Ajuda: de kit de cards a superfície de consulta — 14/10/2026

A primeira versão reaproveitou o `o-grid` de duas colunas do resto do
sistema, e ficou ruim. O motivo é mecânico: quatro das sete seções carregam
tabela e ocupam a linha inteira, então as três curtas — Primeiros passos,
Frete, Dúvidas — **nunca encontravam par** e deixavam meia linha vazia cada
uma. Três buracos e um ritmo aos solavancos.

O erro de fundo era outro: sete painéis idênticos, mesma borda e mesmo
raio, para conteúdos de natureza diferente. A moldura se repetia sem
informar nada.

Refeito a partir de quem usa a página: **aluno no meio da rodada, com prazo
correndo, procurando um dado.** Não é leitura, é consulta. O que decorre
disso:

- **Sumário fixo à esquerda**, acompanhando a rolagem, com a seção corrente
  destacada por `IntersectionObserver`. Conferir a distância de uma praça
  não pode exigir voltar ao topo.
- **Conteúdo em coluna única**, que é o que uma página de referência pede —
  e a tabela de praças ganha a largura inteira em vez de 433 px.
- **Rolagem suave** nas âncoras. A guarda de `prefers-reduced-motion` já
  existia no CSS; o que faltava era a propriedade que ela desliga.

**A barra de distância.** A distância é a espinha do jogo: define o frete na
compra e na venda. Como número solto numa coluna, lê-se uma linha de cada
vez. Com uma barra proporcional atrás do número, a tabela inteira se lê de
relance — João Pessoa a 181 km contra Porto Alegre a 4.034 km deixa de ser
comparação de dígitos. O número continua escrito: a barra é redundância, e
não o único portador da informação.

### A Ajuda não tinha os dados para decidir — 14/10/2026

`distancia_km` e `demanda_maxima` **não apareciam em template nenhum do
sistema**. O aluno escolhia para onde enviar sem saber a distância, que
define o frete, nem quanto a praça absorve, que limita a venda — e sem ver
de quais praças cada matéria-prima vem.

Entraram três seções, todas lidas do banco e não escritas à mão:

- **Matérias-primas**, com preço por kg e as praças fornecedoras do §7.1,
  cada uma com a distância ao lado.
- **Praças**, ordenadas por distância, com o teto de demanda por produto e
  quais matérias-primas cada uma fornece.
- **Frete e capacidade**: R$/km de MP e de produto, carga e descarga,
  capacidade do caminhão, desconto de frete de retorno, minutos por máquina
  e operadores por máquina.

A página ganhou um sumário com âncoras: com as tabelas novas, achar a
distância de uma praça no meio da rodada viraria rolagem.

Isto não contraria a regra de não antecipar ao aluno o efeito das escolhas
dele. São parâmetros públicos do mercado, iguais para todas as equipes e
necessários **antes** da decisão — o mesmo motivo pelo qual a tabela de
produtos já estava ali.

### O botão anulava a multa do §11.2 — 14/10/2026

O §11.2 impõe 10% sobre o caixa à equipe que não submete. A multa olhava
apenas a existência da linha de submissão, criada pelo botão "Enviar
submissão". Faltava verificar se havia decisão dentro dela.

O resultado eram três casos, e o terceiro era brecha:

| | Multa 10% | Valores repetidos |
|---|---|---|
| Não submeteu | sim | sim |
| Submeteu com decisões | não | não |
| **Submeteu vazio** | **não** | **sim** |

A equipe que clicava sem registrar nada recebia o tratamento do §11.2 — a
repetição automática dos valores da rodada anterior — **sem a multa que o
§11.2 impõe junto**. Era a estratégia dominante para quem não quisesse
jogar: um clique por rodada.

A leitura que corrige é a do próprio título da seção: *"Tratamento de
Decisões Não Informadas"*, e o gatilho é *"caso o grupo não tenha submetido
**suas decisões**"*. O objeto da frase são as decisões, não o formulário.
Quem envia vazio não informou decisão nenhuma.

As variáveis decisórias são as quatro que o §11.2 lista — compras,
produção, vendas (o envio, que carrega o preço) e investimentos. Decidir
sem submeter continua sendo multado: o §11.2 exige as duas coisas.

**O indicador do §15.4.c passou a usar a mesma função.** Ele tinha critério
próprio (`total_ofertado > 0`, só distribuição). Duas definições de
"decidir" divergem na primeira mudança, e o professor veria o relatório de
consistência contradizer a penalidade aplicada no extrato.

A Ajuda passou a publicar a regra inteira: antes dizia só "a equipe recebe
penalidade", sem o percentual e sem o caso da submissão vazia.

**"Decidir não operar" não é exceção — questão levantada e fechada em
14/10/2026.** Ao implementar, perguntei se a regra deveria distinguir
"esqueci de decidir" de "decidi segurar caixa nesta rodada", e se a segunda
mereceria confirmação explícita em vez de multa.

A resposta do dono do produto encerra o assunto, e o argumento é melhor que
a pergunta: **numa empresa real, o gerente que paga funcionários e custos
fixos não tem a opção de não operar.** A inatividade não é uma jogada
disponível; é omissão.

O modelo já era coerente com isso antes mesmo da multa — o §11.2 manda
assumir "todos os custos da rodada normalmente", e a equipe inativa termina
pagando folha, armazenagem e perda de perecível. Ela não economiza por não
operar: só perde mais. A multa fecha o único caminho que ainda restava para
atravessar a rodada sem custo de atenção.

### Sorteio igualitário, cooldown e evento único — 14/10/2026

Quatro decisões do dono do produto, tomadas juntas porque se sustentam:

**Todos os eventos têm a mesma chance.** O §8.4 define probabilidades
distintas (15/20/20/15/15/15); o sorteio passou a tratar todo evento
elegível por igual. A coluna `probabilidade` continua gravada com o valor
do documento — o banco segue fiel, o que mudou foi a política. Reverter é
trocar um parâmetro, não migrar dado. **Pendente de ratificação do Dr. Pio.**

**Cooldown de verdade.** Até aqui o evento recente era apenas penalizado no
peso, nunca bloqueado. O motivo era sólido: cooldown duro achata
probabilidades distintas — com pesos 60/30/10, bloquear duas rodadas os
transforma em 33/33/33, destruindo a configuração em silêncio. **A decisão
de igualar as chances tirou o chão dessa objeção**: não há peso a preservar,
e o bloqueio por 3 rodadas passou a ser a ferramenta certa. Com 19 eventos
no pool sobram ao menos 16 candidatos. Se o pool ficar menor que a janela,
o cooldown é solto antes de deixar a rodada sem evento, porque o §8.2
garante que "sempre haja um evento ativo".

**Evento único por turma.** O surto de gripe acontece no máximo uma vez. Na
segunda, a equipe já conhece preço e efeito exatos: deixa de ser decisão sob
incerteza e vira conta. É o único marcado assim.

**30% de chance de evento duplo (B4/RN-10).** A RN-10 prevê "até 2 eventos
aleatórios simultâneos"; agora a rodada sai com dois em 30% das vezes. O
total nunca passa de dois, contando o que o professor marcou na abertura —
a seleção manual continua disponível na criação da rodada.

**Três eventos logísticos favoráveis** entraram no pool: *Nova rota
pavimentada* (−15% por três rodadas), *Acordo setorial de fretes* (−12%) e
*Janela portuária antecipada* (−8% no insumo). O §8.4 só tinha greve e
enchente — nada que aliviasse a logística.

### O surto foi ratificado, com emenda: afastamento único — 14/10/2026

O Dr. Pio aceitou o evento de decisão, **com uma emenda**: o afastamento
deixa de ser sorteado numa faixa e passa a ser valor único. Todas as
equipes que recusarem a imunização perdem 25% da força de trabalho.

A razão é competitiva, e é boa: duas equipes que tomam a mesma decisão não
podem terminar a rodada com perdas diferentes por sorte — todas precisam ter
a mesma chance de ganhar.

Minha proposta original sorteava entre 15% e 35%, para que recusar fosse
aposta e não aritmética. O argumento não some, mas perde para a simetria num
jogo que também avalia. E vale registrar o que eu não tinha percebido: **a
emenda aproxima o evento do §8.2 em vez de afastá-lo.** A faixa esticava o
"afeta todos os grupos de maneira igual"; o valor único cumpre a frase ao pé
da letra. A divergência que eu havia levantado contra o §8.2 fica menor do
que era.

O campo `impacto_percentual_minimo` foi removido — existia só para o piso da
faixa, e campo que nada lê é dívida.

### Dois comandos de apoio, e as pendências viraram documento — 14/10/2026

**`seed_turma_demo`** monta uma turma completa do zero: três equipes de três
alunos, CEO definido, parque de largada materializado e, com
`--abrir-rodada`, a rodada 1 pronta. Serve para o ensaio antes da aula e
para ter base limpa depois de auditoria sem apagar o que já existe.

`--limpar` remove **somente** a turma de mesmo nome. Não existe opção de
limpar o banco inteiro, de propósito: um comando que apaga turma alheia por
descuido não tem como ser desfeito em sala.

**`ensaio_de_rede`** instrumenta o §11.1. Mede a resposta do painel sob a
carga de uma turma (mediana, p95, pior caso, consultas SQL) e cronometra o
fechamento, dizendo se cabe na janela de um minuto do cron. **Não substitui
o ensaio com alunos reais** — só ele mede a rede da instituição —, mas tira
a medição do improviso.

**`docs/RATIFICACOES_PENDENTES.md`** reúne os seis pontos que dependem de
decisão do autor da especificação, cada um com o que o documento diz, o que
o sistema faz, por que divergem e como reverter. Pendência que mora só no
diário de implementação não chega a quem decide.

### §15.4 implementado: o questionário de avaliação — 14/10/2026

Era a maior lacuna de especificação do projeto. O que existia era
`/feedback/`, caixa de sugestão livre: não é questionário, não tem escala e
não produz dado comparável entre turmas — justamente o que o §15.4 pede
para embasar o ajuste de regras.

As três partes do documento, implementadas:

- **§15.4.a — questionário do aluno.** Nove itens em escala Likert de cinco
  pontos, nos quatro temas que o documento lista (clareza e usabilidade,
  relevância do conteúdo, aprendizados percebidos e engajamento, sugestões),
  mais dois campos abertos. Abre quando a última rodada do ciclo fecha —
  "ao final do ciclo do jogo".
- **§15.4.b — questionário do docente.** Seis itens nos três temas do
  documento (ementa, competências, facilidade de gestão) e observações
  abertas sobre os grupos. O docente responde a qualquer momento: ele
  acompanha o ciclo inteiro.
- **§15.4.c — relatórios de uso.** Rodadas realizadas, participação por
  grupo, submissões em tempo, consistência nas decisões e variação entre
  desempenhos, por turma.

Os enunciados moram em `app/services/avaliacao.py`, não no template: item
que exista só no HTML não entra na consolidação, e a resposta vira dado
órfão.

O consolidado mostra média **e distribuição** por item. Média sozinha
esconde polarização — 1 e 5 em partes iguais dão a mesma média que todo
mundo em 3, e numa amostra de turma essa diferença é a informação.

**"Consistência nas decisões"** foi interpretada como a parcela das rodadas
submetidas em que a equipe de fato registrou operação: o §11.2 faz a
submissão vazia repetir a rodada anterior, e é isso que o indicador expõe.
O documento não define a métrica; a interpretação está marcada aqui.

### §2.1 implementado: operação offline temporária — 14/10/2026

O §2.1 pede que os grupos "trabalhem em suas análises e decisões sem a
necessidade de estarem constantemente conectados", com conexão exigida
"apenas nos momentos de envio". O §2.1.1 fecha o escopo: "o simulador não
poderá ser operado inteiramente offline".

Dois níveis:

- **Rascunho local.** O que o aluno digita no painel sobrevive a uma queda
  de rede, por rodada, em `localStorage`, e some depois do envio.
- **Service worker.** O ORION é renderizado no servidor: sem ele, quem
  perde a rede e troca de tela recebe a página de erro do navegador. Agora
  a casca e as telas já visitadas abrem offline, com aviso de que os dados
  são da última carga.

**Não há fila de sincronização, de propósito.** O §2.1.1 diz que o envio
exige conexão e o §11.1 fecha a rodada no instante exato do prazo.
Submissão entregue depois do prazo porque estava enfileirada furaria a
regra e seria injusta com quem enviou em tempo. Todo POST vai direto à rede.

**Duas dependências externas quebravam o offline, e nenhuma estava
documentada.** Quatro telas carregavam o Chart.js de `cdn.jsdelivr.net` e o
`base.html` buscava as fontes no Google Fonts. Sem internet não havia
gráfico e a tipografia caía no fallback — e com o service worker seria
pior: a tela abriria com o gráfico faltando, sem explicação. Ambos passaram
a ser servidos pela aplicação, e um teste varre os templates para impedir
que um CDN volte.

**Condição de infraestrutura:** service worker só registra em HTTPS. O
projeto já força SSL em produção, mas se o laboratório servir em HTTP puro
na rede interna o registro falha em silêncio — a aplicação funciona, sem a
parte offline. Confirmar com a instituição antes da aula.

### §11.1: a janela do fechamento — 14/10/2026

O §11.1 diz que "o fechamento ocorre automaticamente no momento exato do
prazo-limite". A submissão já era barrada no instante exato —
`obter_rodada_ativa` filtra `fim__gt=agora` —, então a janela do cron nunca
decidiu quem entra. Ela decidia quanto a turma espera pelo resultado: o job
rodava a cada cinco minutos, e passou a rodar a cada minuto.

### O bloqueio de produção parava a tela, não a fábrica — 14/10/2026

`bloqueio_producao` é efeito de estado previsto no modelo desde o início.
Era verificado só no registro da ordem, pelo painel: a ordem registrada
antes de o evento entrar era produzida no fechamento assim mesmo.

Efeito pela metade é pior que efeito nenhum — a tela dizia "produção
bloqueada por evento nesta rodada" e o relatório da rodada mostrava
produção. `executar_producao` passou a zerar o teto quando há evento de
bloqueio vigente, e o ajuste informa o motivo ao CEO, como a RN-05 exige.

Com o efeito agora completo, entrou o décimo evento do pool estendido,
**Apagão na região**, e as probabilidades foram redistribuídas para
continuar somando 100%.

### A Ajuda não dizia como a nota é formada — 14/10/2026

A tela listava os primeiros passos e as características dos produtos, mas
sobre a classificação dizia apenas onde ver a posição. **Sustentabilidade
não aparecia em tela nenhuma do sistema** — o §12.1 e o §12.7 a apontam
como o diferencial pedagógico do modelo, ela pesa 0,10 na nota, e o aluno
não podia perseguir um critério cuja existência desconhecia.

A seção nova traz os cinco eixos do §12.2 com o que cada um mede, e o
desempate do §12.5. Os pesos saem da configuração da turma de quem está
vendo, não de tabela fixa: o §12.2 permite ajustá-los por rodada, e uma
tabela escrita à mão mentiria na primeira alteração do professor. Visitante
anônimo vê os padrões do §12.4.

Isto não contraria a regra de não antecipar ao aluno o efeito das escolhas
dele: o modelo de avaliação é público por definição do §12, e conhecê-lo
antes é condição para decidir — diferente de avisar, durante a jogada, o
que vai acontecer por causa de uma decisão específica.

### Surto de gripe: o primeiro evento com decisão da equipe — 07/10/2026

**PENDENTE DE RATIFICAÇÃO DO DR. PIO.** Está implementado e funcionando, mas
depende de duas confirmações dele para valer em sala.

Até aqui todo evento era passivo: sorteia, aplica igual para todos, calcula.
O surto faz uma oferta — imunizar a equipe por um valor por trabalhador — e o
resultado depende da resposta de cada equipe. Quem aceita paga no fechamento
e atravessa a rodada; quem recusa, ou não responde, tem uma parcela da força
de trabalho afastada.

O efeito sai da própria RN-06: "cada máquina exige 2 trabalhadores para
funcionar. Máquinas sem operadores não produzem". Menos operadores derruba o
teto da linha pelo degrau da fórmula, não por regra de três.

**A parcela afastada é sorteada numa faixa (15% a 35%), não fixa.** Com valor
conhecido o aluno calcula uma vez qual lado é mais barato e nunca mais pensa
no assunto; com faixa, recusar é aposta — que é o que o §8.6 diz querer
ensinar ("prática da gestão de riscos e planejamento de contingência"). O
painel diz o preço e que há risco, nunca o tamanho dele. O sorteio acontece
uma única vez, no fechamento, e fica gravado em `DecisaoEventoGrupo`, para o
número não mudar a cada consulta do relatório.

Não responder equivale a recusar: nada foi pago. É o tratamento que o §11 dá
à omissão.

**O que precisa de ratificação:**

- **§8.2** — "o evento sorteado afeta todos os grupos de maneira igual". A
  oferta é igual para todos; a consequência depende da decisão. É leitura,
  não o texto.
- **§8.3** — a tabela de variáveis afetadas não lista força de trabalho nem
  caixa, que é onde o surto atua.

### Pool estendido de eventos aleatórios — 07/10/2026

O §8.4 traz seis eventos cujas probabilidades somam 100%, e o seed apagava
do banco qualquer evento fora dessa lista — justamente para a soma não
quebrar. Ampliar o repertório exige mexer na tabela do documento.

A solução não mexe. Os seis continuam sendo o padrão, com as probabilidades
do §8.4 intactas. A turma que ligar `GameConfig.eventos_estendidos` passa a
sortear também um pool de oito eventos fora da especificação, que somam 100%
entre si — com o pool ligado, metade dos sorteios cai no documento e metade
na extensão. Turma sem a opção sorteia exatamente o §8.4.

Os oito: Tarifação externa, Retração de consumo, Entrada de concorrente,
Alta do combustível, Atraso de fornecedores, Safra regular, Avaria no
armazém e Baixa sazonal no frete.

Três lacunas do §8.4 guiaram a escolha:

- **O eixo econômico só sobe.** Há o *Boom de consumo* de +15% e nada
  simétrico. *Retração de consumo* e *Entrada de concorrente* fecham isso.
- **O eixo logístico só pune.** Greve e enchente, nenhum favorável. Entrou
  *Baixa sazonal no frete*.
- **Nada atinge o planejamento de compra.** *Atraso de fornecedores* usa
  `atraso_mp`, efeito de estado que já existia e nenhum evento acionava.
  *Avaria no armazém* faz o mesmo com `quebra_estoque`.

**`duracao_rodadas` só valia para eventos de estado.** O §8.2 ressalva
"reversão automática dos impactos na rodada seguinte (salvo eventos
recorrentes)" e o campo existe no modelo desde o início, mas
`eventos_da_rodada` só devolvia o que fora sorteado *naquela* rodada: um
evento percentual de três rodadas durava uma, em silêncio. Nenhum dos seis
do §8.4 expunha isso, porque todos têm duração 1. Agora a vigência é
calculada para qualquer modo, e a *Tarifação externa* dura as três rodadas
que declara.

Fora do escopo desta entrega, por dependerem de ratificação do Dr. Pio:

- **Surto de gripe com oferta de vacinação.** Seria o primeiro evento com
  decisão da equipe — oferta uniforme, resultado dependente da escolha.
  Contraria a letra do §8.2 ("o evento afeta todos os grupos de maneira
  igual") e exige variáveis que o §8.3 não lista (força de trabalho e
  caixa).
- **Apagão com `bloqueio_producao`.** O efeito de estado existe, mas é
  verificado apenas no registro pela tela; o fechamento não o honra. Evento
  que o usasse teria efeito parcial.

### A caixa de sugestões escrevia no servidor sem login — 25/09/2026

`FeedbackView` era um `FormView` sem `LoginRequiredMixin`, e o link está no
cabeçalho para quem não entrou. Qualquer visitante podia acrescentar linhas a
`docs/roadmap.md` — um arquivo do servidor — sem limite de envios e sem
deixar registro de quem foi.

O campo também aceitava quebras de linha, gravadas cruas como `- {texto}`
num markdown: um envio só podia forjar uma lista inteira de itens. Agora o
texto é colapsado numa linha.

**O teste dessa tela nunca rodou.** `test_feedback.py` tinha uma função no
estilo pytest (`def test_feedback_saves_suggestion(client, tmp_path)`), e o
runner do Django só coleta `TestCase`. A tela ficou sem cobertura real desde
o início. Reescrito como `TestCase`, com os três casos.

Na mesma passagem, `@login_required def home` foi removida: a rota usa
`HomeView`, e a função era código morto.

### A home descrevia um ranking que não existe — 25/09/2026

O §12.2 define **cinco** eixos ponderados; o §12.4 dá os pesos. O painel
"Ranking multicritério" da tela inicial listava quatro, e um deles —
"participação de mercado" — não é critério nenhum, é sub-ranking.

O que faltava era **Sustentabilidade (DS)**, justamente o eixo que o §12.1 e
o §12.7 apontam como o diferencial pedagógico do modelo ("responsabilidade
ambiental", competências dos ODS). O eixo está implementado
(`pontuacao.sustentabilidade`, peso 0,10) e pesa na nota — mas o aluno não
era informado de que ele existe em nenhuma tela.

O texto passou a nomear os cinco. A tela de **Ajuda continua sem explicar
como a nota é calculada**: diz apenas onde ver a posição. Fica registrado.

### Uma equipe de cinco alunos não tinha como ser cadastrada — 25/09/2026

O §5 diz: "cada grupo deve possuir no mínimo 3 e no máximo 6 participantes".
A validação e o POST cumpriam os dois limites — há teste de seis integrantes
passando desde o começo. **A tela não.**

`MembroFormSet` era criado com `extra=0` e `min_num=3`: três campos fixos e
nenhum botão de adicionar. Uma equipe de quatro, cinco ou seis alunos só
entraria no sistema por quem soubesse montar o POST à mão. O caso de teste
que "provava" o limite de seis montava o formulário direto no cliente de
teste, nunca pela tela — por isso o defeito atravessou a suíte inteira.

Agora são seis campos, os três últimos marcados como opcionais, e os que
ficarem em branco não viram integrante. Menos de três continua recusado.

**A edição oferecia todos os usuários do sistema.** `GrupoForm.membros` usava
`User.objects.all()`: o professor via os alunos de todas as turmas e a si
mesmo numa lista única de caixas. Não é só desconforto — o CEO é resolvido
por `membros.filter(tipo_usuario="lider_grupo")`, então marcar ali o líder de
outra equipe podia trocar o CEO deste grupo. A lista passou a trazer os
integrantes da própria equipe e os alunos sem equipe.

### A configuração era gravada na turma errada — 25/09/2026

Cada `Jogo` tem a sua `GameConfig`, e o fechamento lê a do jogo da rodada
(`fechar_rodadas`: `config = rodada.jogo.config`). A tela de parâmetros e o
assistente gravavam sempre em `GameConfig.objects.get_or_create(id=1)`.

No banco de desenvolvimento, a Turma 2026.2 usava a config `id=2`. O
professor abria "Parâmetros do jogo", mudava o capital inicial ou os pesos
do §12.4, salvava — e a turma dele continuava igual. A escrita ia para a
config do "Jogo Principal", sem aviso. É o mesmo defeito estrutural do
ranking, e mais grave: lá era leitura errada, aqui era escrita silenciosa no
lugar errado.

As duas telas passaram a operar sobre a configuração da turma em foco, com o
mesmo seletor do ranking e o nome da turma no título. Sem turma (grupos
avulsos), continua sendo a `id=1`.

No mesmo exame do assistente:

- **Não perguntava o número de rodadas.** É o parâmetro do §5 que decide
  quando a classificação final libera; a turma nascia com o padrão e ninguém
  via. Agora é campo obrigatório do passo 1, entre 3 e 12.
- **A revisão mostrava `True` e `False` crus** e não dizia de qual turma
  eram os números — justamente a pergunta que o passo 3 existe para
  responder antes de salvar.

### A conferência final não conferia nada — 25/09/2026

O §10.3 poe "Decisoes por Rodada" com compras, producao, comercializacao e
investimentos, e o §11.2 faz da submissao o ato que fecha a rodada para a
equipe. A tela existia; o ultimo passo antes de submeter, nao.

**A etapa de conferência resumia tudo num número errado.** Dizia "Compra ·
12 registro(s) disponível(is) para conferência" — sem dizer o quê, quanto,
para onde nem por quanto. E os 12 eram de **todas as rodadas**: na rodada
corrente a equipe tinha comprado 4 vezes. Agora cada decisão da rodada
aparece com o efeito e o valor ("500 kg de MP1 — Fortaleza · chega na
rodada 5 · R$ 2.290,50"), e rodada sem decisão diz isso.

**A tela misturava rodadas.** Envios, investimentos e produções vinham com
o histórico inteiro. A tela decide uma rodada; o histórico é da tela de
Relatórios, e o painel geral continua com tudo.

**A submissão pedia um texto que ninguém lê.** O formulário exigia
"descrição" e "quantidade": `Decisao.descricao` e `.quantidade` não são
lidos por regra nenhuma — o fechamento e o lembrete só consultam se a
submissão existe. Virou um botão, e o texto passou a ser gravado pelo
sistema. O teste da primeira turma provava a idempotência pelo texto
digitado; passou a prová-la pelo que importa: a segunda submissão não cria
nem altera registro.

Também: o saldo de matéria-prima aparecia só na etapa de compra, uma aba
adiante da decisão que ele governa. Passou a aparecer também na produção,
ao lado da capacidade da linha — as duas restrições do §13.7 juntas.

### Responsividade das telas — varredura de 25/09/2026

Medido `scrollWidth` contra `clientWidth` em 15 telas, a 375 px e a 320 px,
nos dois perfis. Três defeitos:

**Selo de frase esticava o painel.** `.o-badge` tem `white-space: nowrap` —
certo para "Enviado", errado para "Prazo vencido há 10 horas · aguardando
fechamento". O aviso do gerenciamento empurrava o painel para fora da tela.
O selo que carrega frase usa `o-badge--bloco` e quebra linha; nenhum selo
passa de `max-width: 100%`.

**Item de grid não encolhe.** A Ajuda rolava 1.324 px na horizontal: a
tabela de produtos esticava a coluna do `.o-grid`, apesar de estar num
`o-tablewrap` com rolagem própria. Item de grid nasce com `min-width: auto`
— `.o-grid > * { min-width: 0 }` resolve na raiz.

**Seis tabelas exigiam gesto lateral no celular.** O ranking já resolvia
isso: no celular cada linha vira cartão com o rótulo da coluna ao lado do
valor. O padrão estava preso a `.o-table--ranking`; virou
`.o-table--cartoes` e passou a valer para participação dos grupos, grupos
por turma, execuções de jobs, produtos da Ajuda, fluxo de caixa,
consolidado, resultado base e classificação final. A DRE ficou de fora de
propósito: são duas colunas, e virar cartão afastaria a conta do valor —
ali bastou deixar o rótulo quebrar linha.

Também: caixas de marcação tinham 13 px de altura (o alvo de toque pede
44); a caixa passou a 20 px dentro de uma linha de 44. E o mapa tinha a cor
da parede escrita à mão, o que no tema claro punha uma mancha preta sob um
mapa branco — virou token por tema (`--o-mapa-parede`, `--o-mapa-sombra`).

### Evento determinado pelo professor — RN-10, implementada em 25/09/2026

A RN-10 do §5 não estava implementada, e o guia a registrava como `AUSENTE`
("fica como Sprint 29"). Ela diz, literalmente:

> A cada rodada, o sistema pode ativar até 2 eventos aleatórios simultâneos.
> A ativação é definida pelo moderador ou aleatoriamente, conforme
> configuração. [...] Redução de demanda por cidade (ex: -30%). [...] Os
> eventos aleatórios são informados na abertura da rodada.

Três coisas que pareciam invenção nova estão no documento: **dois eventos na
mesma rodada**, **ativação pelo moderador** e **efeito por cidade**. A
abertura da rodada é o lugar que a própria regra aponta.

A decisão B4 (2026-09-18) escolheu o §8.2 para o **sorteio**, e isso não
mudou: o sorteio continua tirando um evento por rodada, pelos pesos do §8.4.
O que entrou é a ativação pelo moderador, que convive com ele.

Como ficou:

- Sem tocar em nada, a rodada segue no sorteio — o comportamento anterior.
- O professor pode escolher um evento do catálogo do §8.4 **ou** descrever
  um novo pelo efeito: o que afeta (demanda, custo de produção, custo de
  transporte), se ajuda ou prejudica, percentual ou valor absoluto, e em
  quais praças (nenhuma marcada = todas). Ele escolhe em palavras; o sinal é
  responsabilidade do sistema — "ajuda" na demanda vira `+20%`, "ajuda" no
  custo vira `−15%`.
- Marcando "deixar também um evento sorteado acontecer", a rodada tem os
  dois (RN-10). O sorteio exclui o que já está na rodada: repetir o mesmo
  evento seria anunciar duas vezes a mesma notícia — e violaria a unicidade.
- O evento do professor nunca entra no sorteio de outras rodadas
  (`Evento.manual`, probabilidade 0) e pertence à turma que o criou.

Limites registrados de propósito:

- O criador simplificado oferece só os três tipos que o fechamento aplica
  por rodada. `greve` e `perda_estoque` são eventos de **estado** no §8.4,
  com mecânica própria (duração, retenção de entregas), e continuam vindo do
  catálogo.
- Valor absoluto só existe nos eventos do professor; o catálogo do §8.4 é
  todo percentual.
- Dois eventos do mesmo tipo **compõem** o efeito: dois que encarecem a
  produção encarecem as duas vezes.

### Telas de gestão por turma — 25/09/2026

Com mais de uma turma no mesmo sistema, cada tela de gestão precisa dizer de
qual turma está falando. Além do ranking (acima):

- **Abrir rodada** (§10.3, §11.1): a tela passou a saber a próxima rodada de
  cada turma e a avisar quando a anterior ainda não fechou — antes o número
  era digitado de cabeça. O prazo virou campo de data e hora nativo.
- **Grupos**: lista separada por turma, com CEO, integrantes e capital.
- **Execuções de jobs**: uma chamada do `fechar_rodadas` pode encontrar
  rodadas vencidas de turmas diferentes e gravava **uma** execução, sem
  turma e sem número de rodada (a coluna "Rodada" nunca era preenchida).
  Agora cada rodada fechada vira uma execução própria, com turma e número, e
  a tela filtra por turma. Exigiu `ExecucaoJob.jogo` nas duas trilhas de
  migração.
- **Menu** (§10.4): o documento traz dois menus, o do administrador e o do
  CEO, e o sistema tinha um só — o professor via "Painel geral" e "Decisões
  por rodada" de um grupo que ele não tem. Cada perfil passou a ter o seu.

### O ranking do professor mostrava todas as turmas juntas — 25/09/2026

`RankingView` filtrava por jogo apenas para quem **não** é `is_staff`. Para o
professor não havia filtro: a tela juntava numa classificação só os grupos de
todos os jogos do banco, e a rodada de referência saía da maior rodada
fechada de qualquer jogo. Com duas turmas em andamento, a rodada escolhida
podia não existir na turma do professor — que então não via as próprias
equipes na tela do próprio ranking.

O §12 classifica os grupos **de um jogo**: turmas diferentes jogaram rodadas
diferentes, com eventos diferentes, e somar as duas listas não produz
classificação. O ranking por rodada e a classificação final passaram a
recortar por turma, com seletor para o professor (`turma_em_foco`) e o nome
da turma no título. A classificação final já escolhia uma turma sozinha — o
jogo de maior `id` — sem dizer qual; agora segue a mesma escolha e a
identifica. Para o aluno nada muda: ele continua preso à turma do grupo dele,
e `?jogo=` na URL não o tira de lá.

No mesmo exame, uma turma recém-aberta (sem nenhuma rodada fechada) exibia
"Líder da rodada" com 0,00 pontos, mais "Maior lucro R$ 0,00" e "Maior
participação de mercado 0,0%". A lista sem rodada fechada existe só para
mostrar quem está no jogo: os destaques ficaram de fora dela, a linha passou
a dizer "rodada ainda não encerrada" — distinto de "sem operação nesta
rodada", que é o caso do §7.3 — e um aviso explica o estado.

### Mapa das praças — 25/09/2026

O painel mostrava a satisfação da demanda por praça como lista. O §9 põe a
fábrica em Natal-RN e lista dez cidades de venda espalhadas pelo país; a
lista não mostrava a distância nem a dispersão que as decisões de
comercialização enfrentam. O mesmo dado ganhou um mapa: o Brasil de viés,
cada capital no ponto geográfico real e a demanda atendida subindo como
barra dali.

Decisões de implementação, registradas porque restringem quem mexer
depois:

- **SVG inline, sem biblioteca nem CDN** — o §2.1 exige operação offline.
  Os contornos são a malha estadual do IBGE simplificada a 0,7 px
  (`partials/mapa_brasil.svg.html`, 18 KB); as paredes da placa são o
  mesmo desenho repetido com `<use>`, não uma segunda cópia dos traços.
- **As coordenadas não são regra.** As distâncias continuam vindo de
  `Cidade.distancia_km`, como o §9.1 determina. `app/geografia.py` só
  desenha.
- **O mapa é girado 22° e achatado em 0,55.** O giro separa as cinco
  capitais do litoral nordestino, que sem ele se empilham numa coluna de
  10 px; o achatamento é a inclinação do plano, que deixa as barras
  saírem verticais do ponto.
- **A lista continua embaixo do mapa.** Ela é a leitura numérica e o
  equivalente acessível; o mapa responde "onde", ela responde "quanto".
- **Cidade fora do §9.1 não some.** O professor pode cadastrar outras
  praças; elas ficam na lista, identificadas abaixo do mapa.

### D12 · A matéria-prima sai do caixa uma vez — corrigido em 24/09/2026

**O defeito.** O mesmo desembolso era cobrado duas vezes:

- na **compra**, `views` debitava `compra.valor_total` (MP + logística) do
  capital e lançava em `ResultadoFinanceiro.custos`;
- na **produção**, o fechamento debitava de novo o valor da matéria-prima
  consumida, devolvido por `executar_producao`.

**O que o §7 define.** O documento não deixa margem, e em dois pontos:

> §7.2 — *"O custo total será imediatamente debitado do saldo do grupo **na
> rodada da compra**."*
>
> §7.5 — *"Financeiro: **saída de caixa por compras, armazenagem e
> logística**."*

O §7.5 enumera as saídas de caixa que a matéria-prima gera, e **consumo não
está entre elas**. O §7.3 o descreve como movimento de estoque: *"o consumo é
automático e proporcional ao plano de produção e à ficha técnica de cada
produto"*.

**E o §13.9?** Ele diz que *"o custo corresponde ao valor das matérias-primas
consumidas"* — e continua valendo, porque descreve o **custo do produto**, não
um pagamento. É dele que saem o custo unitário gravado na ordem de produção, o
valor do estoque e o **custo das vendas** que o §12.3.2 e o §12.3.3 usam no IE
e no EE. Nada disso foi tocado: a produção continua calculando e gravando o
custo; o que deixou de existir é o segundo débito no caixa.

**Efeito.** O frete de distribuição (§9.2a) continua saindo no fechamento,
porque é despesa da rodada e não foi paga antes. A linha do DRE que somava os
dois passou a se chamar "Compras, investimentos e frete", que é o que ela de
fato contém.

**Não é desvio da especificação** — é a especificação aplicada sem contar o
mesmo dinheiro duas vezes. Fica registrado aqui porque muda o resultado das
rodadas e porque o §13.9, lido isolado, sugere o contrário.

### Quem decide o quê

O Dr. Pio Marinheiro é o Product Owner e autor da especificação. **O desenho
dele tem prioridade.** Onde a implementação se afasta do que ele escreveu, a
mudança não é definitiva até ele ratificar — mesmo quando a motivação é boa e
mesmo quando partiu de instrução do dono do projeto.

Três categorias, com dono diferente:

| Categoria | Quem decide | Exemplos |
|---|---|---|
| **A especificação se contradiz** | Dr. Pio | B1–B5: composição, perecibilidade, capacidade, eventos por rodada, desempate |
| **A especificação é omissa ou não fecha** | Dr. Pio | frete de produto |
| **Contexto de aplicação da turma** | Rafael | D9.1–D9.3: sede, praças regionais, demanda por população |

**Pendências para o Dr. Pio, por ordem de impacto:**

1. **D11 · Variedade de eventos.** O §8.2 pede probabilidade constante; a
   redução de peso do evento recente a torna levemente dependente do
   histórico (até 1,3 p.p. de desvio). Atende ao pedido de variedade do dono
   do projeto, mas afasta-se da letra do documento.
2. **D9.5 · Custo do operador.** Ele escreveu R$ 1.800/mês; a rodada virou o
   período de competência da folha. Leitura, não transcrição.
   (B9 saiu desta lista: o §12 distingue IE de EE e a implementação é que
   havia colapsado os dois — corrigido em 2026-09-23.)

O que **não** precisa dele: correções de bug que não tocam regra de negócio
(imports quebrados, `Decimal` na sessão, fuso horário) e escolhas internas de
código (services, testes, unificação de duplicatas).

### D9 · Desvios deliberados da especificação

Decisões do dono do projeto que **contrariam a documentação de propósito**.
Ficam registradas aqui para ninguém as confundir com divergência acidental.

| # | Tema | O que a spec diz | O que vale | Motivo |
|---|---|---|---|---|
| ~~D9.1~~ | Sede da fábrica | §9: Natal/RN | **§9: Natal/RN** | `REVERTIDO` em 24/09/2026 |
| ~~D9.2~~ | Praças de venda | §9.1: 10 capitais nacionais | **§9.1: as 10 capitais** | `REVERTIDO` em 24/09/2026 |
| ~~D9.3~~ | Demanda por praça | §9.1: tabela digitada | **§9.1: a tabela, por produto** | `REVERTIDO` em 24/09/2026 |
| ~~D9.4~~ | Fornecedores de MP | §7.1: cidades nacionais | **§7.1: a tabela dele** | `REVERTIDO` em 24/09/2026 |
| D9.5 | Custo do operador por rodada | §14.2.4: R$ 1.800/mês + RN-06: rodada = 1 semana | **R$ 1.800 por rodada**, sem conversão por tempo | o professor define o prazo livremente; converter por tempo decorrido faria o custo da mesma decisão mudar conforme o prazo |
| D9.6 | Sigilo da rodada aberta | não previsto | **resultado só aparece após o fechamento** | é um jogo de competição; desempenho alheio antes da submissão muda a decisão de quem ainda não decidiu |
| D11 | Variedade de eventos | §8.2: "probabilidade **constante** de ocorrência" | **peso reduzido do evento recente** (×0,05 / ×0,30 / ×0,65), nunca bloqueio | bloquear achata os pesos: com 3 eventos de 60/30/10, cooldown duro os transforma em 33/33/33 |
| D10 | Unidade do frete de MP | §7.2: R$ 1,50 por km **por kg** | **R$ 1,50 por km por VIAGEM de caminhão**; os valores do §7.2 ficam intactos | `RESTAURADO` em 24/09/2026 — ao pé da letra o jogo é injogável; ver abaixo |
| D13 | Teto de rodadas | RN-02: "mínimo de 3 e máximo de **12**" | **3 a 15**, com 12 disponível | pedido de Rafael em 07/12/2026, para turmas com mais aulas |
| D14 | Caixa negativo | sem regra; §11.3.d cita "financiamentos" sem definir | **empréstimo compulsório** do tamanho do rombo, 3,5% a 5,0% por rodada | o §11.2 ao pé da letra produz caixa negativo e o documento não diz o que vem depois |
| D15 | Catálogo de aprimoramentos | §14 não conhece nenhum dos quatro | **catálogo v2**: dosagem inteligente, armazenagem regional, valorização profissional e capacitação técnica | revisão estratégica de 07/12/2026; os quatro projetos substituídos continuam valendo para quem os comprou |

**D13, D14 e D15 aguardam ratificação** — itens 8 a 13 de
`RATIFICACOES_PENDENTES.md`, cada um com a pergunta e o custo de reverter.
Estão no sistema porque o piloto precisa rodar, não porque a regra foi aceita.


**Reversão de D9.1–D9.4 em 24/09/2026.** A pedido do dono do projeto, a base
voltou a ser a do documento: fábrica em Natal, as dez praças do §9.1 com a
distância e o teto de absorção tabelados, e os fornecedores do §7.1.

Duas correções vieram junto:

- O §9.1 tabela **"Demanda Máxima (unid./produto)"** — o mesmo teto vale para
  cada produto. O rateio 50/30/20 entre A, B e C que o seed aplicava não
  existe em documento nenhum.
- **B10 encerrado.** O limiar de 1.000 km do DS₃ ficara inócuo na base
  regional (máximo de 437 km) e tinha sido recalibrado para 200 km. Com São
  Paulo a 2.896 km e Porto Alegre a 4.034 km ele volta a discriminar, e o
  parâmetro voltou ao valor do §12.3.4.

**Natal não é praça de venda.** Aparece duas vezes em dezesseis documentos, e
nas duas como origem: "de onde partem todos os envios" (§9) e "o custo de
envio de produtos **de Natal-RN para** cada cidade" (§9.2a). Não há dado de
consumo local. Incluí-la criaria uma praça de frete zero — `calcular_frete`
devolve custo zero em distância zero —, o que tornaria "escoar tudo em casa" a
jogada dominante e esvaziaria o §9.2a e o DS₃. Decisão do dono do projeto em
24/09/2026: fica só como origem.

O equilíbrio do jogo volta ao do documento: o recurso escasso é a capacidade
produtiva, não a demanda.

| Cenário | Capacidade de A (5 grupos) | Demanda de A | Razão |
|---|---|---|---|
| §9.1 (em vigor) | 15.000 | 66.000 por produto | 0,23x — falta capacidade |

O recurso escasso deixa de ser produção e passa a ser demanda. Isso ativa a
curva de sensibilidade a preço e o investimento em marketing, que estavam
praticamente inertes enquanto a demanda superava a oferta. Se ficar punitivo
demais, o ajuste indicado é **reduzir as máquinas iniciais**, não inflar a
demanda — inflar quebraria a proporcionalidade com a população.

**D11 · Variedade de eventos sem falsear os pesos.** O cooldown original
bloqueava o evento das duas rodadas anteriores. Isso torna a probabilidade
dependente do histórico e, com poucos eventos, destrói a configuração do
professor: medido com 3 eventos de pesos 60/30/10, um cooldown duro de 2
rodadas os achata para **33/33/33**.

A solução é reduzir o peso do evento recente, nunca zerá-lo — ele continua
possível, só fica improvável. Medido em 3.000 rodadas com os 6 eventos do
§8.4:

| | Sem ajuste | Cooldown duro de 2 | **Peso reduzido** |
|---|---|---|---|
| Repetição consecutiva | 16,9% | 0% | **1,2%** |
| Repetição em 3 rodadas | 42,7% | 25,5% | **23,8%** |
| Desvio máximo dos pesos | 0,1 p.p. | 1,5 p.p. | **1,3 p.p.** |

O peso reduzido ganha do cooldown duro na variedade **e** na fidelidade aos
pesos, e degrada com elegância quando há poucos eventos configurados. Os
multiplicadores estão em `PENALIDADE_EVENTO_RECENTE`.

**Frete de produto acabado** também usa o caminhão. Correção de uma
afirmação errada da auditoria de 2026-09-18: dizia que a distribuição não
cobrava frete nenhum. Ela cobrava — inline em `views.py`, com a taxa de
R$ 0,10/km/unidade. O erro veio de procurar o cálculo em `fechar_rodadas.py`
e no `economia_service`, quando ele estava na view.

O problema real era outro: a taxa não tinha origem documental e era
**linear**, então sair de 40 para 41 unidades mudava o frete em 2% e não
havia lição de planejamento de carga. Com o caminhão, dobra:

| Envio para Natal (172 km) | Frete antigo | Frete novo |
|---|---|---|
| 40 unidades de A (1 caminhão cheio) | R$ 688,00 | R$ 1.360,00 |
| 41 unidades de A (2 caminhões, 51%) | R$ 705,20 | **R$ 2.720,00** |

A mensagem de confirmação passa a dizer quantas viagens e qual a ocupação.

As distâncias e populações da tabela regional são aproximadas e devem ser
conferidas contra IBGE e rota real antes do uso em sala (`ORION-C-27`).

Consequências já mapeadas das decisões:

- **B3** tinha o parâmetro legado `capacidade_maquina = 100`, que não
  correspondia a nenhuma versão e não entrava no cálculo real. Foi removido
  (`ORION-C-20`).
- **B4** mantém o "até 2 eventos" como evolução futura (Sprint 29), com modelo
  probabilístico próprio.
- **B5** não está implementado como descrito em nenhuma das versões; exige os
  5 eixos do §12.2 (`ORION-C-07`).

---

## 4. Matriz de conformidade

> `CONFORME` significa código validado pela suíte automatizada. A suíte
> reconstruída passou com 232 testes em 2026-09-19.

### 4.1 Cadastro, acesso e configuração

| Regra | Origem | Status | Onde |
|---|---|---|---|
| Perfis aluno / CEO / professor | RF.01 | `CONFORME` | `models.User.tipo_usuario` |
| CEO por rodada, só ele submete | RF.01, RN-03 | `CONFORME` | `models.CEOGrupoRodada`, `PainelGrupoView` |
| Auditoria de submissão (usuário, data/hora, IP) | RF.01 | `CONFORME` | `models.AuditoriaSubmissaoRodada` |
| Grupo com 3 a 6 participantes | RN-02 | `CONFORME` | `forms.MembroFormSet` (`min_num=3`, `max_num=6`) |
| Capital inicial R$ 1.000.000 | RN-02 | `CONFORME` | `GameConfig.capital_inicial` |
| 40 máquinas iniciais (15 A / 15 B / 10 C) | RN-02 | `CONFORME` | `views.CAPACIDADE_PADRAO_POR_CODIGO` |
| 80 funcionários iniciais (2 por máquina) | RN-02 | `CONFORME` | `garantir_capacidades_grupo`, `test_primeira_turma` (padrões iniciais) |
| Senha mínima de 8 caracteres com letras e números | RN-01 | `CONFORME` | `LetterAndDigitPasswordValidator`, também aplicado em `MembroForm` |
| Número de rodadas entre 3 e 12 | RN-02 | `CONFORME` | `GameConfig`/`GameConfigForm`, `test_regras_iniciais`; limite da rodada usa o jogo selecionado |

### 4.2 Produção

| Regra | Origem | Status | Onde |
|---|---|---|---|
| Máquinas dedicadas por linha, sem compartilhar | §13.4 | `CONFORME` | `CapacidadeProdutoGrupo` |
| Tempo por unidade: A 2 min, B 4 min, C 5 min | §13.3 | `CONFORME` | seed `produtos` |
| Máquina sem 2 operadores não produz | §14.3, RN-06 | `CONFORME` | `capacidade_unidades_rodada`: `min(maquinas, operadores // 2)` |
| Produção parcial quando falta MP ou tempo | §13.7 | `CONFORME` | `fechar_rodadas` |
| Só unidades inteiras | §6.3 | `CONFORME` | `int(minutos_total // tempo)` |
| Custo de produção = MP consumida | §13.9 | `CONFORME` | `services/producao.py` |
| Capacidade por máquina: 400 min | §13.4 (decidido B3) | `CONFORME` | `CapacidadeProdutoGrupo.minutos_por_maquina = 400` |

### 4.3 Matéria-prima e logística

| Regra | Origem | Status | Onde |
|---|---|---|---|
| 4 MPs com preços 3,00 / 5,50 / 8,00 / 15,00 | §7.1 | `CONFORME` | seed `materias_primas` |
| Recebimento na rodada seguinte (D+1) | §7.2 | `CONFORME` | `CompraMateriaPrima.rodada_pedido` |
| Frete de MP a R$ 1,50/km por viagem de caminhão | §7.2 (valores) + D10 | `DESVIO RATIFICADO` | `services/logistica.calcular_frete_materia_prima` |
| Armazenagem de MP a 2% do valor de compra | §7.4 | `CONFORME` | `fechar_rodadas` |
| Fornecedores por cidade | §7.1 | `CONFORME` | `views.MATERIA_PRIMA_FORNECEDORES` |
| Desconto de R$ 0,50/km por viagem de retorno | §7.2.1 (valores) + D10 | `DESVIO RATIFICADO` | `services/logistica.calcular_frete_materia_prima` |
| Frete de produtos acabados | §9.2a + decisão de calibração | `CONFORME` | R$ 5,00/km + R$ 500,00 de carga/descarga por viagem em `services/logistica.calcular_frete` |

### 4.4 Comercialização e demanda

| Regra | Origem | Status | Onde |
|---|---|---|---|
| 10 praças do §9.1, com distância até Natal e teto por produto | §9.1 | `CONFORME` | `seed_dados_base`, `test_base_pracas` |
| Curva de sensibilidade a preço 5x / 3x / 2x / 1x / 0,5x | §9.2c | `CONFORME` | `fechar_rodadas.calcular_peso_preco` |
| Alocação proporcional ao peso, limitada ao enviado | §9.2b, §9.2c | `CONFORME` | `fechar_rodadas` |
| Demanda máxima por cidade e produto | §9.1 | `CONFORME` | `DemandaCidadeProduto` |
| Estoque na praça após venda parcial | §9.2b, §6.2 | `CONFORME` | A sobra válida é oferecida na rodada seguinte pelo preço já registrado, sem novo frete. A validade continua contada desde a produção e o saldo aparece na aba Mercado e preços. |
| Planejamento da compra | §7.1, §7.2, RN-05 | `CONFORME` | Fornecedores válidos, saldo, limite restante, custo estimado de mercadoria e frete e previsão de chegada na rodada seguinte. |
| Infraestrutura por setor | Adendo do módulo optativo | `PILOTO` | Armazém de 240 para 360 t por R$ 24 mil, frota de 12 para 18 t por viagem por R$ 48 mil e automação com ganho de 15% por R$ 60 mil. Investimentos independentes, debitados na aquisição e ativos a partir da rodada seguinte. Os custos aparecem no DRE e os setores ativos no mapa da fábrica. |
| Equipamentos da fábrica e clima da equipe | [Adendo do piloto](PILOTO_MODULOS.md) | `PILOTO` | Doze aquisições com custo, ganho medido e representação por área. Quatro eventos de satisfação e presença no conjunto estendido. |
| Armazenagem de produtos a 2% do custo unitário | §6.4 | `CONFORME` | `fechar_rodadas` |
| Perecibilidade do produto B (1 rodada) | §6.2 | `CONFORME` | `Produto.validade_rodadas` |

### 4.5 Investimentos

| Regra | Origem | Status | Onde |
|---|---|---|---|
| Máquinas ativam na rodada seguinte | §14.2.2 | `CONFORME` | `Investimento.rodada_ativacao` |
| Aplicação financeira a 1,5% por rodada, juros compostos | §14.4 | `CONFORME` | `TAXA_APLICACAO_FINANCEIRA_RODADA` |
| Fator de marketing: `Mc = 1 + 0,20 · ln(1+Ic) / ln(1+10000)` | §14.1.1 | `CONFORME` | `services.marketing.fator_de_investimento`, com teto de R$ 10.000 e testes de curva, teto e retorno marginal em `test_marketing` |
| Salário do operador R$ 1.800/mês | §14.2.4, §14.3 | `CONFORME` | `CUSTO_OPERADOR_POR_RODADA`: cada rodada fecha uma folha integral, sem pró-rata de calendário |
| Custo da máquina R$ 8.000 | §14.2.4 | `NAO_VERIFICADO` | — |
| Limite de expansão de +50% sobre as máquinas iniciais | §14.2.1 | `CONFORME` | `services.investimentos.limite_de_expansao` bloqueia compras acima do teto, inclusive pendentes; `test_regras_investimento` |

### 4.6 Eventos aleatórios

| Regra | Origem | Status | Onde |
|---|---|---|---|
| Sorteio automático por rodada | §8.2 | `CONFORME` | `services/eventos.py` + comando agendado; isolamento por jogo e idempotência em `SortearEventosRodadaCommandTest` (20/09/2026) |
| Evento aplicado igualmente a todos os grupos | §8.2 | `CONFORME` | `EventoRodada` por rodada |
| Os 6 eventos nomeados do §8.4 | §8.4 | `CONFORME` | `seed_dados_base` |
| Probabilidades 15 / 20 / 20 / 15 / 15 / 15 | §8.4 | `DESVIO REGISTRADO` | Valores originais mantidos para referência. O sorteio dá a mesma chance a cada evento elegível; ver item 5 de `RATIFICACOES_PENDENTES.md` e `services/eventos.py`. |
| Impactos específicos por evento (ex.: greve retém 30% das entregas) | §8.4 | `CONFORME` | `services/retencao.py` + `Evento.retencao_entregas_percent` |
| Frase indicativa por evento | §8.5 | `CONFORME` | `Evento.frase_indicativa`, exibida no boletim |
| Até 2 eventos simultâneos | RN-10 | `CONFORME` | Pode haver um segundo evento sorteado com chance de 30%, sujeito à elegibilidade. A abertura também permite configurar eventos pelo moderador. |
| Ativação do evento pelo moderador | RN-10 | `CONFORME` | `RodadaCreateView.registrar_evento_manual`, bloco "Evento da rodada" em `rodada_form.html` |
| Efeito de evento por cidade (ex.: −30% de demanda) | RN-10 | `CONFORME` | `Evento.cidades`; vazio significa todas, como o catálogo do §8.4 |
| Quatro eventos locais adicionais | Extensão opcional por turma | `IMPLEMENTADO` | Feiras industriais: demanda +12% em Recife e Fortaleza. Capacidade de transporte: frete −8% para Porto Alegre. Desvios rodoviários: frete +12% para João Pessoa, Recife e Maceió. Compras adiadas: demanda −10% em São Paulo e Rio de Janeiro. Todos duram uma rodada. |
| Efeito em valor absoluto | RN-10 | `PARCIAL` | só nos eventos criados pelo professor; o catálogo do §8.4 é todo percentual |

### 4.7 Fechamento, financeiro e ranking

Os módulos opcionais de [pesquisa, pessoas e armazenagem](PILOTO_MODULOS.md)
ampliam as decisões e o DRE com parâmetros de piloto. O adendo descreve
ativação por turma, congelamento da configuração, sigilo e efeito contábil.

| Regra | Origem | Status | Onde |
|---|---|---|---|
| Fechamento automático no prazo | §11.1 | `DIVERGENTE` | O painel bloqueia decisões ao vencer o prazo; o serviço local consulta `fechar_rodadas` a cada 1 s, além da duração do comando. Não há garantia do instante exato exigido pelo DOCX 11, mas a janela técnica foi reduzida. Transação por rodada e retomada após falha verificadas em `FechamentoRecuperacaoTest` (20/09/2026). Ensaio HTTP isolado de migração, seed e rodada vencida concluído em 21/09/2026; validar a tolerância na rede da instituição antes da aula. |
| Bloqueio de edição após o prazo | §11.1 | `CONFORME` | `permite_edicao` |
| Penalidade de 10% por não submeter | §11.2, RN-04 | `CONFORME` | `fechar_rodadas.caixa_base_para_penalidade` usa o saldo de caixa da rodada anterior; na primeira rodada usa o capital inicial. Protegido por `FechamentoRodadaPenalidadeTest`. |
| Decisões omitidas repetem a rodada anterior | §11.2 | `CONFORME` | `services/fechamento.py` |
| Consolidado persistido por grupo e rodada | §11.3d | `CONFORME` | `ConsolidadoRodadaGrupo` |
| Ranking multicritério de 5 eixos (EO, DF, EE, SD, DS) | §12.2 | `CONFORME` | `services/pontuacao.py` |
| Pesos 0,30 / 0,25 / 0,15 / 0,20 / 0,10 | §12.4 | `CONFORME` | `parametros.PESOS_EIXOS`, ajustáveis por `GameConfig.ranking_pesos` |
| Critérios de desempate | §12.5 (decidido B5) | `CONFORME` | `pontuacao.ordenar_classificacao`, aplicado em `RankingView` |
| Restrição de investimento após 2 rodadas de caixa negativo | RN-09 | `CONFORME` | `investimentos.impedimento_para_investir` |

### 4.8 Telas (§10)

| Tela | Perfil | Status | Rota |
|---|---|---|---|
| Inicial | todos | `CONFORME` | `/` |
| Login | todos | `CONFORME` | `/login/` |
| Painel do grupo | CEO, membro | `CONFORME` | `/painel/` — inclui o mapa das praças do §9.1 |
| Decisões por rodada | CEO | `CONFORME` | integrado ao painel |
| Relatórios financeiros | todos | `CONFORME` | `/relatorios/` — DRE e Fluxo de Caixa via `services/dre.py` |
| Configuração do jogo | professor | `CONFORME` | `/config/`, `/config/wizard/` |
| Abrir rodada | professor | `CONFORME` | `/abrir_rodada/` |
| Grupos | professor | `CONFORME` | `/grupos/` |
| Ranking | todos | `CONFORME` | `/ranking/` — classificação, destaques da rodada e evolução do grupo |
| Ajuda | todos | `CONFORME` | `/ajuda/` |
| **Encerramento da rodada** | CEO | `CONFORME` | `/encerramento/`, `EncerramentoRodadaView` — DRR, posição na rodada, evento e composição dos custos (§11.3) |
| **Relatórios comparativos** | todos | `CONFORME` | `/relatorios/comparativos/`, `RelatoriosComparativosView` |
| **Classificação final** | todos | `CONFORME` | `/classificacao/`, `ClassificacaoFinalView` |
| **Gerenciamento do jogo** (abrir rodada + monitorar participação) | professor | `CONFORME` | `/gerenciamento/` — desde 25/09/2026 também lista a rodada de prazo vencido ainda não processada |
| **Painel de controle / Suporte** | professor | `CONFORME` | `/gerenciamento/`, `GerenciamentoJogoView`; execução e falhas de jobs em `/jobs/` |

---

## 5. Backlog priorizado

IDs no formato `ORION-C-nn` (C de conformidade), para não colidir com os IDs
antigos do extinto `docs/BACKLOG.md`.

### P0 — decisões que destravam o resto

- `ORION-C-01` `CONCLUIDO` (2026-09-18) — B1 a B5 decididos pela política "a
  documentação decide"; ver seção 3. **B5 tem confiança baixa** e vale ratificar
  com o Dr. Pio.
- `ORION-C-26` `CONCLUIDO` (2026-09-19) — B7 foi resolvido pela regra explícita
  do §7.2: R$ 1,50/km por kg adquirido. O §7.2.1 reduz R$ 0,50/km por produto
  remetido para a mesma cidade, limitado à quantidade adquirida.
- `ORION-C-02` `CONCLUIDO` (2026-09-19) — Removido o cálculo legado paralelo.
  O desconto cruzado é calculado apenas em `services/logistica.py`, com as
  quantidades e os valores definidos no §7.2.1.

### P1 — regras de negócio divergentes da especificação

- `ORION-C-03` `CONCLUIDO` (2026-09-18) — Semear os 6 eventos do §8.4 com nome, tipo, impacto, frase
  indicativa e as probabilidades 15/20/20/15/15/15. Inclui campo novo
  `frase_indicativa` e migração.
- `ORION-C-04` `CONCLUIDO` (2026-09-18) — Substituir a probabilidade igual pelo sorteio ponderado pelas
  probabilidades fixas.
- `ORION-C-05` `CONCLUIDO` (2026-09-18) — Retenção de entregas em
  `services/retencao.py`. Os impactos percentuais (custo de MP, custo
  logístico, demanda) já existiam; o que faltava era a retenção, e ela estava
  modelada como **queda de demanda na cidade** — a carga chegava, o mercado é
  que comprava menos, e na rodada seguinte não voltava nada. Agora a entrega é
  de fato retida: reaparece como envio da rodada seguinte sem cobrar frete de
  novo (o caminhão já saiu), e o perecível retido é perdido, como o §8.4 manda.
  Vale também para matéria-prima.
  `Evento` ganhou `retencao_entregas_percent` porque a greve tem **dois**
  efeitos (+30% no custo logístico *e* 30% retido) e `impacto_percentual`
  só comporta um.
- `ORION-C-06` `CONCLUIDO` (2026-09-18) — Fator de marketing logarítmico do
  §14.1.1 em `services/marketing.py`, com teto de +20% e saturação em
  R$ 10.000. A curva linear anterior estava duplicada em `views.py` e em
  `fechar_rodadas.py` e era inerte: o teto documental (R$ 10.000) rendia 1,02.
  A tabela de exemplo do §14.1.3 **não** reproduz a fórmula (declara 1,038 onde
  a fórmula dá 1,150, e salta de 1,051 para 1,200 entre R$ 5.000 e R$ 10.000,
  degrau que nenhuma curva logarítmica produz); vale a fórmula, que é contínua
  e bate nos dois extremos declarados.
- `ORION-C-07` `CONCLUIDO` (2026-09-18) — Ranking multicritério dos 5 eixos em
  `services/pontuacao.py`, com os pesos do §12.4 e o desempate do §12.5. O
  score anterior combinava quatro métricas que não existem em documento algum
  e Sustentabilidade não era calculada em lugar nenhum. `RankingView` passou a
  ler `ConsolidadoRodadaGrupo`, que é onde os eixos e a receita bruta vivem —
  sem eles não há como aplicar o desempate. A tabela de exemplo do §12.6 não
  reproduz a fórmula do §12.2 com os pesos do §12.4 (G1 daria 77,9 e a tabela
  declara 75,35); vale a parte normativa, fórmula e pesos.
- `ORION-C-08` `CONCLUIDO` (2026-09-19) — Custo do operador em R$ 1.800 por
  rodada; a rodada é o período de competência da folha, sem pró-rata de
  calendário, pois o professor define livremente o seu prazo.
- `ORION-C-09` `CONCLUIDO` (2026-09-18) — Teto de +50% sobre o parque inicial
  (§14.2.1), em `services/investimentos.py`. O limite é sobre o parque do
  grupo, não por linha de produto — o §14.2.1 justifica o teto por "restrições
  físicas do espaço industrial", e o que acaba é o galpão. Compra ainda não
  processada já consome o limite, senão bastava parcelar para furá-lo. O painel
  mostra quanto resta.
- `ORION-C-10` `CONCLUIDO` (2026-09-19) — Produto acabado cobra R$ 5,00/km
  mais R$ 500,00 de carga e descarga por viagem de até 12.000 kg. A calibração
  arredonda a referência de carga geral da ANTT para preservar a imersão e
  fazer distância e consolidação de carga influenciarem a competição.
- `ORION-C-11` `CONCLUIDO` — `GameConfig.numero_rodadas` já carrega
  `MinValueValidator(3)` e `MaxValueValidator(12)`, e o formulário de
  configuração é `ModelForm`, então a validação roda. Item era falso alarme.
- `ORION-C-12` `CONCLUIDO` (2026-09-18) — RN-09 em
  `services/investimentos.py`: dois fechamentos consecutivos com caixa
  negativo bloqueiam novos investimentos. **Resgate de aplicação financeira
  fica de fora** — é justamente o caminho de quem precisa de caixa, e a regra
  restringe investir, não desinvestir.

### P2 — telas que faltam

- `ORION-C-13` `CONCLUIDO` (2026-09-19) — Tela de Encerramento da Rodada em
  `/encerramento/`, com o resultado da última rodada fechada do próprio grupo.
- `ORION-C-14` `CONCLUIDO` (2026-09-19) — Relatórios Comparativos em
  `/relatorios/comparativos/`, com gráficos de desempenho e escopo isolado
  por jogo.
- `ORION-C-15` `CONCLUIDO` (2026-09-18) — DRE e Fluxo de Caixa em
  `services/dre.py`, apresentados na própria tela de Relatórios Financeiros,
  como o §10.3 descreve (uma tela, não duas). Os dois fecham: o DRE soma
  exatamente o lucro gravado e cada linha do fluxo soma exatamente o saldo
  gravado. A linha "Compras e investimentos" é o resíduo entre o caixa e o
  resultado — é ela que mostra ao aluno para onde o dinheiro foi antes de
  virar receita.
- `ORION-C-16` `CONCLUIDO` (2026-09-19) — Classificação final em
  `/classificacao/`, liberada após todas as rodadas configuradas fecharem.
  Soma os cinco eixos e a receita do ciclo e aplica o desempate do §12.5.
- `ORION-C-17` `CONCLUIDO` (2026-09-19) — Ranking em `/ranking/` exibe o
  líder, o maior lucro e a maior participação de mercado da rodada, além do
  histórico de posição e pontuação do grupo do usuário em cada rodada fechada.
- `ORION-C-18` `CONCLUIDO` (2026-09-19) — Gerenciamento em `/gerenciamento/`
  lista, por rodada aberta, o CEO, o estado da submissão e o horário de envio
  de cada grupo.

### P3 — dívida e higiene

- `ORION-C-19` `CONCLUIDO` (2026-09-19) — Removido `homeold.html`, template
  órfão sem rota, referência no código ou correspondência na especificação.
- `ORION-C-20` `CONCLUIDO` (2026-09-19) — Removido o parâmetro legado
  `capacidade_maquina = 100`, inclusive da migração consolidada; a capacidade
  efetiva permanece 400 minutos por máquina e produto, conforme §13.4 e decisão B3.
- `ORION-C-21` `CONCLUIDO` (2026-09-19) — Removido `services/vendas.py` e seu
  teste isolado: contrariavam a alocação competitiva entre grupos definida na
  §9.2(c) e já implementada em `fechar_rodadas.py`.
- `ORION-C-22` `CONCLUIDO` (2026-09-19) — A aplicação passou a usar por padrão
  a trilha consolidada `migrations_ci`, que sobe limpa. A sequência antiga em
  `migrations/` permanece apenas como histórico e não é mais executada.
- `ORION-C-23` `CONCLUIDO` (2026-09-18, verificado em 19/09) — Cobrir `export_resultados_pdf` e `export_resultados_excel`
  com teste (52 linhas sem execução; CSV e JSON já têm).
- `ORION-C-24` `CONCLUIDO` (2026-09-18, revalidado em 21/09) — Cobrir `PainelGrupoView.post` (63 de 176 linhas sem execução). `test_evento_estado_bloqueia_producao` protege o bloqueio por evento de estado e `test_evento_de_custo_de_transporte_encarece_o_frete` protege o multiplicador percentual do frete.
- `ORION-C-25` `CONCLUIDO` (2026-09-19) — Gates elevados: núcleo de 85 para
  90 e periférico de 60 para 70. A medição de 239 testes alcançou 92% e 81%,
  respectivamente.

---

## 6. Registro de 2026-09-18

Bugs corrigidos, todos com teste que falha sem a correção:

- Import quebrado em `sortear_eventos_rodada` (`sortear_eventos` → `sortear_evento`).
  O comando roda a cada minuto por `django_crontab` e falhava com `ImportError`
  em toda execução: o sorteio de eventos nunca acontecia.
- `/config/wizard/` respondia 500 em toda requisição — `Decimal` não serializa
  em JSON na sessão. O assistente nunca passou da etapa 1.
- `/grupos/novo/` respondia 500 em toda requisição — `GrupoCadastroForm`,
  `MembroFormSet` e `User` usados sem import, e o template não renderizava o
  formset. Não era possível criar equipe alguma.

Outros:

- Redesenho das telas em torno do trilho de rodada, com contagem regressiva.
- Relatórios financeiros como painel visual (KPIs com variação, composição de
  custo por origem, trajetória por rodada).
- `TIME_ZONE` de UTC para `America/Fortaleza`; `LANGUAGE_CODE` para `pt-br`.
- Gate de cobertura separado em núcleo (85%) e periférico (60%), porque
  `views.py` e `management/commands/*` estavam **fora da medição** — foi por
  isso que o import quebrado passou pelo CI.
- Smoke que entra em toda rota do `urlpatterns` como visitante, membro e
  professor, exigindo nenhum 5xx.

Estado da suíte ao final: **102 testes**, núcleo 91%, periférico 71%.

### Sessão seguinte — classificação, marketing e relatórios contábeis

- `ORION-C-07`: os cinco eixos do §12 (`services/pontuacao.py`), com os pesos
  do §12.4 e o desempate do §12.5. `ConsolidadoRodadaGrupo` ganhou
  `eo/df/sd/ds_percent` e `valor_estoques`; `eficiencia_estoque_percent` passou
  a guardar o EE documentado em vez de uma métrica caseira.
- `ORION-C-06`: fator de marketing logarítmico, única implementação para a
  tela do aluno e para o fechamento.
- `ORION-C-15`: DRE e Fluxo de Caixa na tela de Relatórios Financeiros.
- `default_ranking_pesos` passou a devolver os cinco eixos; as quatro chaves
  antigas não correspondiam a nada da especificação.
- `ORION-C-09` e `ORION-C-12`: teto de expansão do parque e bloqueio de
  investimento por caixa negativo, as duas regras que existiam na
  especificação e em lugar nenhum do código.
- `ORION-C-05`: retenção de entregas de verdade, no lugar do corte de demanda
  que fingia representá-la.
- `ORION-C-23` e `ORION-C-24`: cobertura de `export_resultados_pdf`/`excel` e
  dos caminhos de erro de `PainelGrupoView.post` (capital, estoque e escopo),
  do bloqueio de produção por evento de estado e do multiplicador percentual
  do frete por evento.

Duas decisões que ficaram registradas como divergência, não como erro: as
tabelas de exemplo do §12.6 e do §14.1.3 não reproduzem as próprias fórmulas
que ilustram. Em ambos os casos vale a fórmula. (Em 24/09/2026 o Product
Owner confirmou que os valores das duas tabelas são **ilustrativos, não
reais** — ver B6 na seção 3.)

Verificação (2026-09-19): o Docker voltou e a suíte inteira rodou — **232
testes, todos OK**, sem nenhuma regressão. As três apostas de onde quebraria
(retenção de entregas, `RankingView`, tuplas do seed) estavam erradas. Gates:
núcleo passou o 85%, periférico em 79%.

Ponto em aberto para o Rafael: grupo que não opera na rodada tira DS = 80 e
EO = 20, porque "não teve perdas" e "não comprou longe" são verdade quando não
houve operação. É a fórmula do §12.3 ao pé da letra. Se isso for exploração
indevida, o caminho é zerar os eixos sem atividade. (O caso irmão disso no EE
— estoque zero valendo zero — foi resolvido em 24/09/2026; ver B11 na seção 3.)

---

## 7. Como verificar

Sempre via Docker. Nunca criar venv local.

```bash
docker compose run --rm web python manage.py test app --settings=simulador_operacional.settings_test
```

Gates de cobertura, na mesma sequência do CI:

```bash
docker compose run --rm web sh -c "pip install -q coverage==7.6.1; coverage run --rcfile=../.coveragerc-critical manage.py test app --settings=simulador_operacional.settings_test && coverage report --rcfile=../.coveragerc-critical --fail-under=90 && coverage report --rcfile=../.coveragerc-perifericos --fail-under=70"
```

---

## 8. Documentos relacionados

| Documento | Papel |
|---|---|
| `_documentação/TXT/` | Especificação. Fonte da verdade. |
| `docs/GUIA_IMPLEMENTACAO.md` | Este arquivo. O que falta e em que ordem. |
| `docs/RELEASE_CHECKLIST.md` | Passos de release. Ativo. |
| `docs/RUNBOOK_OPERACAO.md` | Operação. Ativo. |

## 9. Prontidão técnica — 20/09/2026

- População das 12 praças: Censo 2022/IBGE com malha 2023; distâncias
  rodoviárias com fontes e consulta registradas. Atualizações no seed
  e demanda derivada preservam D9.1–D9.3.
- Cadastro: e-mails distintos, exatamente um líder, 3–6 participantes e
  transação sem contas órfãs. Os recursos iniciais vêm do jogo selecionado.
- API administrativa: aluno/CEO não podem alterar configurações, catálogo,
  rodadas ou registros por operações de escrita. Decisões seguem pelo painel.
- Configuração: cinco eixos EO/DF/EE/SD/DS na tela e no seed; o fechamento usa
  os pesos do jogo. Não se convertem pesos antigos silenciosamente.
- Migração consolidada não cria mais administrador com senha fixa. Conta
  recém-provisionada neste banco teve senha invalidada; redefinição é interativa.
- Ensaio completo: duas equipes, três rodadas, D+1, produção, distribuição,
  submissão exclusiva, auditoria, sigilo nas telas, resultados e classificação.
- Verificação: **248 testes OK**, cobertura núcleo **93%**, periférico **85%**;
  migrações reais e seed repetido validados em banco temporário sem usuários.
- Operação: roteiro da primeira turma e Compose local com banco persistente
  e processamento periódico. O responsável ainda precisa definir a senha do
  professor e ensaiar navegador/rede/prazo antes da turma.

Esta evidência permite iniciar um ensaio funcional acompanhado com os padrões
RN-02. Não certifica nota pedagógica, carga, customização da planta ou publicação
em produção. As decisões pendentes estão em `docs/RATIFICACOES_PENDENTES.md`
e o que falta fazer, em `docs/HANDOFF_SESSAO.md`.
