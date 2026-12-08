# Pontos para ratificação do autor da especificação

> **Situação em 14/10/2026:** itens 1, 3, 4 e 6 resolvidos. Restam o
> **item 2** (pool estendido, revisão dos enunciados) e o **item 5**
> (questionário do §15.4), ambos aguardando o Dr. Pio.
>
> Entrou um **item 7**: a política de sorteio igualitário, que diverge
> da tabela de probabilidades do §8.4.
>
> **Situação em 07/12/2026:** entraram os **itens 8 a 13** — teto de 15
> rodadas, empréstimo compulsório por caixa negativo e as quatro regras do
> catálogo v2 de aprimoramentos. Todas são de Rafael, todas implementadas e
> testadas, e **nenhuma é do documento**.

Documento para levar ao Prof. Dr. Pio Marinheiro. Cada item descreve **o que
o documento diz**, **o que o sistema faz** e **por que divergem**. Nenhum
deles é escolha de implementação: todos alteram ou interpretam a regra, e a
regra é dele.

Para cada item há uma decisão possível em uma linha. Se a resposta for
"não", a coluna *Como reverter* diz o custo — em todos os casos ele é baixo,
porque nenhuma dessas decisões foi embutida no motor.

Atualizado em 07/12/2026.

---

## 1. Evento com decisão da equipe — "Surto de gripe" — ✅ RATIFICADO (14/10/2026)

**Decisão:** aceito, **com uma emenda**: o afastamento deixa de ser sorteado
numa faixa e passa a ser **valor único**. Todas as equipes que recusarem a
imunização perdem a mesma parcela da força de trabalho — 25%.

**Razão da emenda:** o jogo precisa ser simétrico. Duas equipes que tomam a
mesma decisão não podem terminar a rodada com perdas diferentes por sorte;
todas têm que ter a mesma chance de ganhar.

Vale registrar que a emenda aproxima o evento do §8.2 em vez de afastá-lo: a
faixa esticava o "afeta todos os grupos de maneira igual", e o valor único
cumpre a frase ao pé da letra. A proposta original privilegiava gestão de
risco; o critério adotado é competitivo, e é o do dono do produto.

Implementado e testado. O texto abaixo é o registro da proposta original.

---


**O documento (§8.2):** *"Aplicação uniforme: o evento sorteado afeta todos
os grupos de maneira igual, independentemente de sua praça/cidade."*

**O documento (§8.3):** a tabela de variáveis afetadas lista custo
logístico, entregas, custo das matérias-primas e demanda. Não lista força de
trabalho nem caixa.

**O que o sistema faz:** na rodada em que o evento sai, todas as equipes
recebem a mesma oferta — imunizar a força de trabalho por um valor por
trabalhador. Quem aceita paga no fechamento e atravessa a rodada. Quem
recusa, ou não responde, tem 25% da equipe afastada — o mesmo para todas —
e produz menos pela própria RN-06 ("cada máquina exige 2
trabalhadores; máquinas sem operadores não produzem").

**Por que divergem:** a *oferta* é uniforme, mas o *resultado* passa a
depender da decisão de cada equipe. É uma leitura defensável do §8.2 — e,
pedagogicamente, transforma o evento em gestão de risco, que é o que o §8.6
diz querer ensinar. Mas é leitura, não o texto.

**Pergunta (respondida):** o senhor aceita que um evento faça oferta
uniforme com resultado dependente da decisão da equipe, e que o §8.3 passe a
admitir força de trabalho e caixa entre as variáveis afetadas? — **Sim, com
a emenda do valor único.**

**Como reverter:** desligar o pool estendido na configuração da turma. Ela
volta a sortear exatamente os seis eventos do §8.4, sem alteração de código.

---

## 2. Pool estendido de eventos aleatórios

**O documento (§8.4):** seis eventos, com probabilidades que somam 100%.

**O que o sistema faz:** os seis continuam sendo o padrão, com as
probabilidades originais. A turma que ligar a opção passa a sortear também
dez eventos fora da especificação, que somam 100% entre si — metade dos
sorteios cai no documento, metade na extensão.

**Por que propus:** três lacunas do §8.4 aparecem no uso.

- **O eixo econômico só sobe.** Há o *Boom de consumo* de +15% e nada
  simétrico; nenhuma rodada traz retração de demanda.
- **O eixo logístico só pune.** Greve e enchente; nenhum evento logístico
  favorável.
- **Nada atinge o planejamento de compra.** Nenhum dos seis mexe no prazo
  de entrega da matéria-prima, que é a decisão de antecipação mais difícil
  do jogo.

**Pergunta:** o senhor aprova o pool como opção desligada por padrão? E, se
aprovar, quer revisar os dez enunciados e impactos antes do uso em sala?

**Como reverter:** a opção já nasce desligada. Turma que não a ligar nunca
vê esses eventos.

---

## 3. Dois eventos simultâneos e evento determinado pelo professor

**O documento (§8.2):** *"a cada rodada, o sistema realiza um sorteio
automatizado para selecionar um único evento aleatório"*.

**O documento (RN-10, §5):** prevê *"até 2 eventos aleatórios simultâneos"*,
com *"ativação definida pelo moderador"* e anúncio *"na abertura da rodada"*.

**O que o sistema faz:** segue a RN-10. Na abertura, o professor pode
determinar o evento da rodada e escolher se um segundo, sorteado, ocorre
junto.

**Por que está aqui:** os dois trechos do documento não dizem a mesma coisa.
O sistema seguiu a RN-10 por ser a mais específica, mas a escolha merece
registro.

**Pergunta (respondida):** confirma que a RN-10 prevalece sobre a frase do
§8.2? — **Sim.** Decidido em 14/10/2026: a rodada sai com dois eventos em
**30%** das vezes, nunca mais que dois no total contando o do professor, e a
seleção manual continua disponível na criação da rodada. ✅ **RESOLVIDO**

---

## 4. "Consistência nas decisões" — definição do indicador

**O documento (§15.4.c):** lista entre os indicadores de uso *"submissões em
tempo, consistência nas decisões e variação entre desempenhos"*, sem definir
como medir a consistência.

**O que o sistema faz:** mede a parcela das rodadas submetidas em que a
equipe de fato registrou operação. O §11.2 faz a submissão vazia repetir a
rodada anterior; o indicador separa quem decidiu de quem apenas apertou
"enviar".

**Exemplo que a motiva:** uma equipe submete todas as rodadas no prazo —
participação 100% — sem registrar compra, produção ou envio. O §11.2 repete
os valores da rodada anterior, e na planilha ela parece exemplar.
Participação 100% com consistência 40% é o aluno que aprendeu a clicar no
botão, não a gerir.

**Pergunta (respondida):** a definição serve? — **Sim**, mantida.
✅ **RESOLVIDO**

**Como reverter:** é um cálculo isolado num único módulo; trocar a fórmula
não afeta mais nada.

---

## 5. Itens dos questionários do §15.4

**O documento (§15.4):** lista os **temas** dos questionários — clareza e
usabilidade, relevância do conteúdo, aprendizados percebidos e engajamento,
sugestões de melhoria (alunos); integração com a ementa, desenvolvimento de
competências, facilidade de uso e gestão, observações sobre os grupos
(docentes). Não traz os enunciados.

**O que o sistema faz:** nove itens em escala Likert de cinco pontos para o
aluno e seis para o docente, redigidos a partir desses temas, mais campos
abertos.

**Pergunta:** os enunciados precisam de revisão antes de virarem instrumento
de pesquisa? Se os dados forem usados na dissertação, convém que o senhor
valide o texto de cada item e a escala de cinco pontos.

**Situação:** o Dr. Pio vai submeter o questionário. ⏳ **AGUARDANDO**

---

## 6. Decisões tomadas durante o desenvolvimento, nunca apresentadas

Decididas por Rafael ao longo do projeto, por ausência de definição no
documento. Estão descritas em `GUIA_IMPLEMENTACAO.md` com o código
correspondente.

| Código | Assunto |
|---|---|
| B-4 | Sempre há exatamente um evento por rodada (as probabilidades do §8.4 somam 100%) |
| B-6 | Tratamento do arredondamento nos cálculos de capacidade |
| B-11 | Critério de ordenação quando há empate antes do §12.5 |
| B-12 | Comportamento do estoque de matéria-prima na virada de rodada |
| D-10 | Momento do débito da matéria-prima (na compra, não na produção) |
| D-12 | Tratamento de produto perecível retido por evento logístico |

**Pergunta (respondida):** ratificadas em bloco pelo Rafael em 14/10/2026. A
documentação foi ajustada: o registro de decisões do
`GUIA_IMPLEMENTACAO.md` traz a nota de ratificação, e o B4 foi reescrito
para a regra nova (30% de evento duplo). ✅ **RESOLVIDO**

---

## Ensaio de rede (§11.1) — não é ratificação, é agendamento

O §11.1 exige fechamento *"no momento exato do prazo-limite"*. A submissão
já é barrada no instante exato, e o processamento roda a cada minuto. O que
falta é medir na rede da instituição, com a turma inteira conectada: se o
servidor não aguentar a rajada do último minuto, a equipe que submeter em
cima do prazo perde a rodada por lentidão, não por decisão.

O instrumento de medição está pronto:

```bash
python manage.py ensaio_de_rede --equipes 12 --repeticoes 5
```

Ele mede a resposta do painel sob a carga de uma turma e se o fechamento
cabe na janela de um minuto. **Precisa rodar no servidor da instituição**,
não na máquina de desenvolvimento — é a rede deles que está em questão.

---

## 7. Política de sorteio: chances iguais e cooldown — ⏳ AGUARDANDO

**O documento (§8.4):** probabilidades distintas por evento — 15%, 20%, 20%,
15%, 15%, 15% — que somam 100%.

**O documento (§8.2):** *"cada evento possui uma probabilidade constante de
ocorrência"*.

**O que o sistema faz:** todo evento elegível tem a **mesma** chance, e o que
saiu fica bloqueado por três rodadas.

**Por que:** decisão do dono do produto em 14/10/2026 — evitar que o mesmo
evento se repita, e dar a todas as turmas o mesmo repertório.

Vale notar que as duas mudanças se sustentam. O cooldown duro era recusado
antes porque achata probabilidades distintas (com pesos 60/30/10, bloquear
duas rodadas os transforma em 33/33/33). Com as chances iguais, não há peso a
destruir.

**O que NÃO mudou:** a coluna `probabilidade` continua gravada com os valores
do §8.4. O banco segue fiel ao documento; o que mudou foi a política de
sorteio.

**Pergunta:** o senhor aceita que o sorteio ignore a tabela de probabilidades
do §8.4 e trate todos os eventos por igual?

**Como reverter:** um parâmetro em `app/parametros.py`. Nenhum dado precisa
ser migrado, porque as probabilidades do documento nunca foram apagadas.

---

# Itens abertos em 07/12/2026

Seis regras novas entraram no sistema nesta data. **Nenhuma delas é do Dr.
Pio**, e nenhuma corrige o documento: todas ocupam espaço que o documento
deixa vazio ou divergem dele abertamente. Estão implementadas e testadas
porque o produto precisa rodar o piloto, e estão todas marcadas no código com
o aviso de que são regras de Rafael.

## 8. Rodadas até 15 — ⏳ AGUARDANDO

**O documento (RN-02, §5):** *"12 rodadas"*.

**O que o sistema faz:** o professor configura de 3 a 15. Pode escolher 12.

**Por que:** pedido de Rafael em 07/12/2026, para turmas com mais aulas.

**Pergunta:** o teto pode ser 15, com 12 continuando disponível?

**Como reverter:** quatro pontos, todos listados em `REGRAS_11-2_E_RODADAS.md`
— o validador em `models.py`, o formulário, e dois testes. Nenhum dado migra.

## 9. Empréstimo compulsório por caixa negativo — ⏳ AGUARDANDO

**O documento:** não tem regra de empréstimo. O §11.3.d cita *"pagamentos e
recebimentos relacionados a financiamentos"* sem definir o que são, e o RN-09
trata caixa negativo **restringindo investimento**, não emprestando.

**O que o sistema faz:** a equipe que fecha a rodada com caixa negativo toma
um empréstimo do tamanho exato do rombo. Juros de 3,5% por rodada em uma
parcela; cada rodada a mais de parcelamento acrescenta 0,1 ponto percentual,
até 5,0%. A equipe pode reparcelar na tela de financiamento enquanto nenhuma
parcela foi cobrada.

**Por que:** a aplicação do §11.2 ao pé da letra produz caixa negativo — a
multa de 10% mais os custos repetidos derrubam o saldo —, e o documento não
diz o que acontece depois. Sem regra, o jogo simplesmente seguia com saldo
negativo e sem consequência contábil.

**O que NÃO mudou:** o RN-09 continua valendo. A rodada socorrida por
empréstimo **conta como rodada de caixa negativo** para a restrição de
investimento; é o empréstimo que prova que o caixa fechou negativo, já que o
saldo gravado está em zero.

**Pergunta:** o senhor aceita a regra, e com estes juros?

**Como reverter:** três constantes em `app/parametros.py` para a taxa; para
remover a regra, o bloco de financiamento em `fechar_rodadas.py`. O modelo
`Financiamento` pode ficar: sem o bloco, nenhum registro nasce.

## 10. Sistema de dosagem inteligente — ⏳ AGUARDANDO

**O documento (§6.1):** a composição de cada produto, em kg por unidade.

**O que o sistema faz:** com o projeto comprado, a linha escolhida consome 5%
menos insumo por unidade. A composição em si **não é alterada** — é dela que
sai o peso do produto para o frete, e mexer nela faria a dosagem baratear o
transporte, o que o catálogo não promete.

**Pergunta:** a redução vale sobre o consumo e não sobre a composição?

**Pendência adicional:** a interação com a troca rápida e com a automação não
está definida no catálogo. Hoje são independentes — a dosagem reduz insumo, as
outras duas aumentam minutos — e não se multiplicam.

## 11. Centro de armazenagem regional — ⏳ AGUARDANDO

**O documento (§6.4):** *"custo de 2% sobre o valor de produção unitário de
cada unidade estocada"*.

**O que o sistema faz:** sobre o estoque de A e C parado na praça escolhida, a
taxa cai para 1,5%. Uma praça por projeto.

**Pergunta:** o escopo é uma praça só, escolhida na compra e fixa dali em
diante?

## 12. Programa de valorização profissional — ⏳ AGUARDANDO

**O que o sistema faz:** +2 pontos de satisfação nas rodadas em que houve
produção efetiva e a carga de trabalho ficou entre 65% e 80%.

**Como "produção efetiva" é lida:** a carga apurada no fechamento já ignora as
linhas que produziram zero, então uma carga de 65% prova que a fábrica rodou.
Não há teste separado.

**Pergunta:** essa leitura de "produção efetiva" é a pretendida? E a faixa de
65% a 80% — que é exatamente a faixa de bônus máximo da curva de carga —
premia a mesma coisa duas vezes de propósito?

**Achado de 08/12/2026 — a faixa é inalcançável no início do jogo.** Na turma
simulada de oito equipes, a carga medida ficou em **1,1%** em todas as
rodadas fechadas, e o programa nunca pagou os +2 pontos. A causa não é o
código, que está testado e correto: encher as três linhas na capacidade do
§13.4 (3.000 A + 1.500 B + 800 C por rodada) consome **R$ 14.024.000** de
matéria-prima, contra os **R$ 1.000.000** de capital inicial do §5. A equipe
só consegue comprar insumo para cerca de 1% da capacidade nominal, então a
carga não chega nem aos 50% em que a curva do §13 começa a pagar.

Duas regras ficam inertes junto: o `ajuste_carga` da curva de satisfação,
sempre 0, e as estações ergonômicas, que só recuperam `ajuste_carga`
negativo. É o mesmo descompasso de escala já registrado no **B12** do
`docs/HANDOFF_SESSAO.md`, onde o mercado do §9.1 é 37× a planta do §13.4.

**Pergunta adicional:** a faixa de 65–80% deve ser recalibrada para a carga
que a equipe de fato alcança, ou a premissa é que ela só se torne alcançável
em rodadas adiantadas, depois de o caixa crescer?

## 12-A. A satisfação dos funcionários não está na especificação — ⏳ AGUARDANDO

Levantado em 08/12/2026, a pedido do Rafael, ao auditar a regra.

**O que o documento diz:** nada. A busca por "satisfação" nos 15 capítulos
devolve só a **Satisfação da Demanda (SD)** do §12, que é um eixo do
ranking e não tem relação com pessoas. O único lugar onde o tema aparece é
o **§15.5**, na lista de expansões futuras: "Novo módulo de Recursos
Humanos, simulando decisões de contratação, desligamento, treinamento e
impacto no desempenho."

**O que o sistema faz:** um módulo inteiro. Índice de 0 a 100 partindo de
72, curva de pontos por carga de trabalho, +5 por treinamento avulso,
ajustes por evento, afastamento, e a influência do índice sobre a
capacidade produtiva na rodada seguinte. Quatro aprimoramentos tocam
nele: ergonomia, centro de treinamento (aposentado), capacitação técnica
e valorização profissional.

**Por que isto está aqui:** o módulo é legítimo e está documentado como
calibração do piloto no `docs/PILOTO_MODULOS.md`. O ponto é que **nenhum
dos seus números veio do Dr. Pio** — nem o 72 inicial, nem a curva
50/65/80/85, nem os 5 pontos do treinamento, nem o teto de 10% de perda de
capacidade. São todos escolha de projeto, e o §15.5 trata o módulo como
coisa ainda por fazer.

**Pergunta:** o módulo de pessoas, como está, é a implementação do §15.5
que o senhor pretendia, e os valores de calibração ficam ratificados?

**Achado de 08/12/2026, na mesma auditoria:** o afastamento por evento
**não altera a satisfação**. Na rodada 5 do piloto um evento afastou 25%
dos operadores de todas as equipes e o índice da Equipe Rigel subiu de 92
para 97, só pelo treinamento. O afastamento corta capacidade produtiva na
rodada; chegar à satisfação ele só chega por tabela, porque menos
capacidade com o mesmo plano eleva a carga, e carga acima de 85% tira
pontos pela curva. No piloto esse caminho nunca abre: a carga fica em
torno de 1,6%, pelo teto de capital do item 12. A tela deixou de listar o
afastamento junto das parcelas do índice, porque ali era lido como causa
do número.

**Decisão do Rafael, 08/12/2026:** o sentido era o inverso — não é o
afastamento que deve pesar na satisfação, é a satisfação que deve governar
o afastamento. A regra passou a valer nos dois sentidos:

| índice | capacidade produtiva | afastamento do clima |
| ------ | -------------------- | -------------------- |
| 100    | +10%                 | 0%                   |
| 70     | — (neutro)           | 0%                   |
| 40     | −10% (piso)          | 0%                   |
| 0      | −10%                 | 20%                  |

Além disso, satisfação acima de 70 encurta o afastamento causado por
evento, até metade dele com o índice cheio: quem gosta do lugar volta
antes. O afastamento de evento e o do clima se somam — uma greve não
cancela a desmotivação.

**O que mudou de número no piloto:** a capacidade deixou de ser um teto.
Até aqui o índice só sabia punir abaixo de 70 e acima disso não fazia
nada, de modo que uma equipe com 100 pontos produzia o mesmo que uma com
70. Equipes que vinham fechando com 72 passaram a produzir ~0,7% a mais, e
as medições das melhorias que dependem de volume subiram junto.

**Pergunta:** os valores desta calibração — o neutro em 70, o piso da
perda em 40, os ±10% de capacidade, os 20% de afastamento com o índice
zerado e a metade de alívio na satisfação cheia — ficam ratificados?

## 13. Centro de capacitação técnica — ⏳ AGUARDANDO

**O que o sistema faz:** o treinamento por rodada passa de R$ 12.000 para
R$ 9.000, mantendo os +5 pontos.

**O que NÃO mudou:** o centro de treinamento antigo continua como era, +2
pontos e R$ 12.000, para quem o comprou. São dois projetos distintos, e não um
renomeado — trocar a regra no meio do jogo mudaria o que a equipe pagou para
ter.

**Pergunta:** a turma em andamento pode conviver com os dois catálogos, ou o
senhor prefere que a reformulação alcance quem já tinha o centro antigo?
