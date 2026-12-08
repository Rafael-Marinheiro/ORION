# Pesquisa, pessoas e infraestrutura

O Game Master ativa cada módulo em **Parâmetros do jogo**, na turma escolhida, antes de abrir a rodada 1. Turmas existentes continuam com os módulos desativados. A configuração do piloto é fixa depois da primeira abertura. Os demais parâmetros seguem seu fluxo atual.

## Pesquisa de mercado

Em **Decisões → Mercado e preços**, escolha o produto e a praça. O mapa alterna entre teto público, frete por viagem e demanda estimada das pesquisas compradas. As fichas com distância, teto e frete-base permitem comparar até três praças para o mesmo lote.

O cenário de disputa usa duas ofertas fictícias de volume igual ao da equipe para visualizar o efeito do preço na alocação. A faixa baixa, central ou alta de uma pesquisa contratada pode substituir o teto público na simulação. O preço e a quantidade registrados permanecem disponíveis no formulário.

O CEO contrata uma pesquisa por praça e rodada. O preço inicial sugerido é R$ 6.500, configurável por turma. A confirmação debita o caixa em uma transação com a liberação do relatório. A equipe inteira pode consultar o relatório. Ele reaparece em **Distribuição** e **Revisão** ao consultar uma rodada encerrada. A aquisição entra no DRE da rodada e não é reaproveitada nem conta como submissão.

O relatório traz uma faixa para A, B e C e o histórico mais recente com pelo menos três equipes vendedoras da turma. O preço histórico é ponderado pelas unidades vendidas. A projeção considera o teto público, eventos de demanda anunciados e, quando houver, vendas históricas. O teto ajustado é o limite superior. A faixa parte de 80% do menor valor entre o teto ajustado e o volume do histórico elegível, ou de 80% do teto sem histórico. Ao simular a própria oferta, a participação é editável e começa em 25%. A contribuição estimada desconta insumos das unidades vendidas, frete do lote e pesquisa. Os parâmetros são de piloto.

## Pessoas

Em **Investimentos**, a equipe consulta a capacidade disponível e a trajetória de satisfação. O índice de partida é 72. A rodada avalia a linha mais carregada entre as que operaram. O tempo planejado é comparado com os minutos de máquinas e operadores disponíveis, antes do efeito do índice. Carga moderada pode elevar a satisfação em 2 pontos. Acima de 85%, a perda cresce até 6 pontos a 100%. Sem produção, a carga é neutra.

A tela de satisfação mostra, por rodada fechada, a carga medida e cada
parcela que moveu o índice — carga, treinamento, valorização, eventos e
afastamento. A projeção da rodada aberta traz a carga planejada e, quando a
soma das parcelas passa de 100, o excedente que não entra. Até 08/12/2026
a tela omitia a carga e a valorização, e o aluno via o índice mudar sem a
conta que o produziu.

O CEO pode contratar um treinamento por R$ 12.000 em cada rodada. Ele eleva o índice em 5 pontos no fechamento. Na rodada seguinte o índice move a capacidade nos dois sentidos, a partir do neutro em 70: cai até 10% com o índice em 40 e sobe até 10% com o índice em 100. Abaixo de 40 começam as faltas, que crescem em linha reta até 20% da equipe com o índice zerado; acima de 70 o índice encurta o afastamento causado por evento, até metade dele na satisfação cheia. Os afastamentos de evento e de clima se somam. O índice fica entre 0 e 100. O ranking continua usando os eixos do §12. A satisfação dos funcionários afeta o resultado por meio da capacidade e da presença.

## Infraestrutura por setor

Em **Decisões → Investimentos**, o CEO pode contratar um projeto de cada setor. A aquisição debita o caixa na rodada atual. A capacidade entra em vigor na próxima rodada e a planta da fábrica destaca a área ampliada.

- **Frota ampliada (R$ 48.000).** Passa de 12.000 para 18.000 kg por viagem. O limite vale para compras de insumos, envios e contagem das viagens com desconto de retorno.
- **Armazém ampliado (R$ 24.000).** Passa de 240.000 para 360.000 kg de capacidade interna. O estoque de A e C que couber no armazém tem desconto de 15% na taxa de 2%. O excedente e o estoque nas praças usam a taxa padrão. A manutenção custa R$ 1.000 por rodada ativa. O painel mostra ocupação, excedente, economia e retorno simples.
- **Linhas automatizadas (R$ 60.000).** Aumentam a capacidade nominal em 15% para as máquinas com operadores. O fechamento também considera afastamentos, satisfação e matéria-prima disponível.

As contratações aparecem na revisão e em linhas separadas do DRE. A submissão segue o §11.2. A validade de cada produto continua contada a partir da rodada de produção.

## Novos equipamentos da fábrica

Os 12 projetos podem ser comprados separadamente em **Investimentos → Melhorias da fábrica**. O débito é único e aparece em uma linha própria no DRE. Cada projeto entra em operação na rodada seguinte, se houver uma rodada no calendário. Cada projeto tem o seu cartão com a cena do equipamento; a planta geral da fábrica não é mais o tabuleiro das melhorias, e nenhuma peça é desenhada sobre ela. Quem escolhe linha escolhe entre A, B e C; o centro de armazenagem regional escolhe praça. Os projetos do piloto usam os mesmos limites de caixa e de parque aplicáveis aos demais investimentos.

> **Catálogo v2, revisão de 07/12/2026.** Quatro projetos mudaram: três foram
> substituídos e um reformulado. As quatro regras novas são **de Rafael, não
> do Dr. Pio** — o §14 não conhece nenhuma delas — e aguardam ratificação
> (itens 8 a 11 de `RATIFICACOES_PENDENTES.md`). Os projetos substituídos
> **continuam valendo para quem os comprou**: saíram da oferta, não do jogo.
> Ver `LEGADO` em `app/services/melhorias_fabrica.py`.

| Área | Aquisição | Desembolso | Efeito e unidade medida |
|---|---|---:|---|
| Produção | Ferramental de troca rápida | R$ 9.000 | +8 pontos percentuais de capacidade equivalente na linha selecionada. Em 6.000 min nominais, disponibiliza mais 480 min. O ganho se soma ao da automação antes da influência da satisfação. |
| Produção | Sistema de dosagem inteligente | R$ 16.000 | Reduz em 5% o consumo de insumos da linha escolhida. A receita e o peso do produto não mudam — o §6.1 continua valendo, e com ele o frete: o que cai é só o quanto a linha retira do estoque. O teto por insumo e o consumo usam o mesmo fator, senão a linha produziria menos do que o estoque sustenta. |
| Produção | Manutenção preditiva | R$ 8.000 | Recupera metade da perda de minutos por falha parcial na linha escolhida. Uma interrupção de 20% passa a 10%. Requer eventos estendidos. O bloqueio integral segue a regra original. |
| Armazém | Centro de armazenagem regional | R$ 8.500 | A taxa de 2% do §6.4 cai para 1,5% sobre o estoque de A e C parado na **praça escolhida**. Base própria: o estoque de praça paga a taxa cheia e nunca entrou na parcela elegível da fábrica. Independe do armazém eficiente — um fica dentro da fábrica, o outro na praça. |
| Armazém | Baia de matérias-primas | R$ 6.000 | Desconto de 15% sobre a taxa de 2% para até 120 t na baia, priorizando insumos de maior valor por kg. Com R$ 360.000 de insumos elegíveis, a economia é R$ 1.080 na rodada. |
| Armazém | Inventário com rastreabilidade | R$ 7.000 | Reduz a quebra física em 30% em relação ao impacto original. Uma quebra de 10% passa a 7%. Mede unidades preservadas e perda evitada a preço de custo. |
| Expedição | Terminal de consolidação | R$ 12.000 | Carrega juntas as ofertas da equipe à mesma praça naquela rodada. O frete é rateado pelo peso, e cada oferta conserva quantidade, preço e receita. Duas cargas de 6 t para Fortaleza passam de R$ 6.270 para R$ 3.135 no frete-base. |
| Expedição | Transportadora reserva | R$ 8.000 | Retenção de 30% passa a 24% e a de 20% passa a 16%, em produtos e insumos. Mede as unidades e os kg adicionais que chegam no prazo. Perecibilidade e retenção total por atraso de insumo seguem suas regras. |
| Expedição | Docas de carga rápida | R$ 4.000 | Carga e descarga de produtos passam de R$ 500 para R$ 400 por viagem. A compra equivale à economia de 40 viagens à taxa-base. Com consolidação, a economia é calculada sobre as viagens feitas. |
| Equipe | Centro de capacitação técnica | R$ 7.000 | O treinamento por rodada passa de R$ 12.000 para R$ 9.000, mantendo os +5 pontos do piloto. O benefício é custo menor, não ponto a mais: aparece em `custo_treinamento` no DRE, não na medição de ganhos. |
| Equipe | Estações ergonômicas | R$ 8.000 | Recupera até 2 pontos perdidos por sobrecarga. Uma variação de −6 por carga vira −4. |
| Equipe | Programa de valorização profissional | R$ 7.000 | +2 pontos de satisfação nas rodadas em que houve produção efetiva e a carga ficou entre 65% e 80%. Mede os pontos efetivos após o limite de 100: no teto, o ganho publicado é zero. |

As três melhorias de Equipe exigem o módulo Pessoas.

### Os quatro projetos aposentados

| Projeto | Código | Substituído por |
|---|---|---|
| Célula de produção adicional | `celula` | Sistema de dosagem inteligente |
| Porta-paletes de alta densidade | `estantes` | Centro de armazenagem regional |
| Reserva de operadores polivalentes | `reserva` | Programa de valorização profissional |
| Centro de treinamento | `centro_treino` | Centro de capacitação técnica |

Os quatro **não podem mais ser comprados**, e **continuam funcionando** para as
turmas que os compraram: a ficha, o efeito e a medição seguem íntegros, e o
cartão continua aparecendo marcado como fora do catálogo atual. O código nunca
foi renomeado nem reaproveitado — se tivesse sido, um relatório de 2026.1
afirmaria que a turma comprou um projeto que ela nunca viu. Nada de histórico
foi reescrito. Nos relatórios, minutos são capacidade disponível e unidades preservadas são saldo físico. A receita continua dependendo do volume efetivamente vendido. Economias de frete, armazenagem e perdas entram nas respectivas contas do DRE. Os eixos do ranking continuam apurados pelas regras do jogo. No ensaio com todas as obras, o aporte de R$ 100.500 foi lançado uma vez e os benefícios foram medidos separadamente na rodada seguinte.

## Eventos de satisfação e presença

Com **Pessoas** e **Eventos estendidos** habilitados, o sorteio pode selecionar três ocorrências negativas e uma positiva:

| Evento | Impacto na satisfação | Operadores afastados |
|---|---:|---:|
| Acidente de trabalho | −6 pontos na ocorrência e −3 na rodada seguinte | 10% e depois 5% |
| Interdição do vestiário | −4 pontos por uma rodada | 0% |
| Interrupção no transporte dos funcionários | −3 pontos por uma rodada | 8% |
| Reconhecimento da equipe | +3 pontos por uma rodada | 0% |

O acidente entra no sorteio quando houver ao menos uma equipe com carga de 85% ou mais na rodada anterior. O critério afeta cada equipe elegível da mesma forma, e o evento ocorre no máximo uma vez por turma. A ocorrência e a recuperação aparecem no painel de decisões, com vigência e medida de cada efeito. O afastamento vigente de maior percentual é aplicado ao efetivo para evitar contar os mesmos trabalhadores duas vezes. Os desvios de satisfação se somam e o índice permanece entre 0 e 100. Os valores são de calibração do piloto.

## Acompanhamento e calibração

O Game Master escolhe a turma em **Gerenciamento do jogo**. Durante a rodada, acompanha as submissões e o prazo. Depois do fechamento, consulta pesquisas por praça e rodada, vendas agregadas, gasto médio, cobertura da faixa, satisfação, treinamento e o resultado da armazenagem por equipe. A cobertura compara a faixa com o teto efetivo do motor após os eventos, porque vendas realizadas também dependem da oferta. O DRE e a exportação Excel detalham as rubricas novas.

As áreas **Mapa e pesquisas** e **Resultados** separam o mercado da operação de cada equipe. O gráfico de resultado líquido usa um eixo central para distinguir os valores positivos dos prejuízos. Na fábrica e em Produção, as barras comparam o volume planejado com a capacidade disponível da linha.

O ensaio automatizado `app.tests.test_piloto_turma` usa cinco equipes e cinco rodadas. Professor e equipes passam pelas rotas normais, enquanto o teste controla o relógio e fixa a demanda de um mercado para observar a concorrência. A calibração dos parâmetros com alunos continua sendo uma etapa do piloto.
