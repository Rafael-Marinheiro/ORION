# §11.2 e o teto de rodadas — o que mudou em 07/12/2026

## §11.2 — Tratamento de Decisões Não Informadas

A documentação impõe três coisas ao grupo que não informou decisões no prazo:

1. "Todas as variáveis decisórias do grupo (produção, compras, vendas,
   investimentos, preços etc.) são mantidas nos mesmos valores da rodada
   anterior."
2. "O grupo assumirá todos os custos da rodada normalmente."
3. "O grupo será multado em 10% sobre o valor disponível em caixa ao final da
   rodada anterior."

**O sistema aplicava 3 e cobrava 2. Não fazia 1.** A equipe que sumia não
produzia, não comprava e não vendia — e por isso *economizava*. Na turma de
demonstração de oito equipes, a que perdeu uma rodada de propósito terminou
**em primeiro**, com o maior caixa: deixou de gastar cerca de R$ 600 mil em
insumos e pagou R$ 98 mil de multa. O incentivo estava invertido.

### O que foi feito

`app/services/decisoes_omitidas.py` repete, para a rodada omitida, as
variáveis de operação da última rodada em que o grupo decidiu de verdade:
ordens de produção, pedidos de insumo e envios com os seus preços. A cópia
roda antes da produção no fechamento, e o frete dos pedidos é recalculado —
distância é a mesma, mas o desconto de retorno do §7.2.1 depende do que a
equipe expediu nesta rodada.

A marca de quem não decidiu é tirada **antes** da cópia. Sem isso a cópia
criaria decisões na rodada e a multa deixaria de disparar justamente para quem
ela existe para punir.

A multa também passou a ser gravada em `ResultadoFinanceiro.penalidades`. Ela
já entrava em `custos`, mas o campo que separa penalidade do resto ficava em
zero — e é dele que saem o `total_penalidades` da API e a coluna de
penalidades da exportação do fechamento.

### Duas interpretações que precisam da ratificação do Dr. Pio

**Investimentos não são repetidos.** O §11.2 lista "investimentos" entre as
variáveis mantidas. Ao pé da letra, isso compraria as mesmas máquinas de novo
a cada rodada omitida, e o parque cresceria para quem não joga. Aqui repetem-se
as variáveis de operação, não as aquisições de capital (investimentos,
projetos da fábrica, treinamento, armazenagem) — nenhuma delas é um "valor
mantido": são compras de uma vez só.

**O pedido que não cabe no caixa é descartado.** O §11.2 não trata de
insolvência. Uma equipe sem caixa para repetir a compra não fica com saldo
negativo por uma decisão que não tomou, então o pedido é descartado e contado.

### Um efeito que a documentação não resolve — e a regra que ocupou o vazio

Com a regra completa, a equipe que some na rodada 4 da turma semeada fecha com
**caixa negativo (−R$ 90.829)**: repetiu as compras, pagou a folha e levou a
multa. O §11.2 diz que ela "assumirá todos os custos da rodada normalmente", e
é exatamente isso. Mas a documentação não diz o que acontece com um grupo de
caixa negativo — não há regra de falência nem de bloqueio. O §11.3.d cita
"pagamentos e recebimentos relacionados a financiamentos" e nunca define o que
são.

**Decisão de Rafael, 07/12/2026, pendente de ratificação (item 9 de
`RATIFICACOES_PENDENTES.md`):** a rodada não fecha negativa. A equipe recebe um
**empréstimo compulsório** do tamanho exato do rombo e o caixa fecha em zero.

| | |
|---|---|
| Juros, uma parcela | 3,5% por rodada |
| Cada rodada a mais de parcelamento | +0,1 ponto percentual |
| Teto | 5,0% (atingido em 16 parcelas) |
| Amortização | constante — principal/parcelas, mais juros sobre o saldo devedor |
| Parcelamento máximo | o menor entre as rodadas que restam e 16 |
| Reparcelamento | na tela `/financiamento/`, enquanto nenhuma parcela foi cobrada |

O empréstimo nasce em **uma** parcela, a taxa mais baixa: a equipe não escolheu
tomá-lo, então não se pode cobrar dela a taxa de uma escolha que não fez.
Parcelar é decisão dela, na tela, e parcelar mais alivia a parcela e encarece a
taxa — o que a tela mostra lado a lado, sem conselho.

Onde está: `JUROS_FINANCIAMENTO_*` em `app/parametros.py`, o modelo
`Financiamento` em `app/modelos_operacao.py`, `app/services/financiamento.py`,
o bloco de financiamento em `fechar_rodadas.py` e `FinanciamentoView`.

**Duas coisas que o empréstimo quase quebrou em silêncio:**

1. **O RN-09.** A restrição de investimento por "saldo negativo por duas
   rodadas consecutivas" lia o `saldo_caixa` gravado — que o empréstimo acabou
   de zerar. A restrição teria desaparecido do jogo sem que nada acusasse.
   `caixa_negativo_consecutivo` passou a contar como negativa a rodada que tem
   um `Financiamento`: é o empréstimo que prova que o caixa fechou negativo.
2. **O DRE.** A parcela entrava em `custos_totais` sem linha no relatório, e
   `conferir_dre` passou a devolver diferença. A parcela ganhou campo próprio
   (`ConsolidadoRodadaGrupo.custo_financiamento`, migração
   `0030_custo_financiamento`) e linha no DRE. Um relatório didático que não
   fecha não ensina contabilidade — ensina a desconfiar do relatório.

## Teto de rodadas: 12 → 15

O RN-02 do §5 diz: "O administrador do jogo determina o número de rodadas
(mínimo de 3 e máximo de 12)."

O teto do sistema subiu para 15, a pedido de Rafael em 07/12/2026, para caber
o ciclo longo da turma de demonstração. **A mudança diverge do RN-02 e ainda
não foi ratificada pelo Dr. Pio.** O piso de 3 continua.

Onde está: `GameConfig.numero_rodadas` (`app/models.py`),
`GameConfigForm.numero_rodadas` (`app/forms.py`) e as migrações
`app/migrations/0027_rodadas_ate_15.py` e
`app/migrations_ci/0022_alter_gameconfig_numero_rodadas.py`. Voltar para 12 é
trocar o número nesses quatro lugares — nenhuma outra regra lê este teto.
