# Pesquisa, pessoas e infraestrutura

O Game Master ativa cada módulo em **Parâmetros do jogo**, na turma escolhida, antes de abrir a rodada 1. Turmas existentes continuam com os módulos desativados. A configuração do piloto é fixa depois da primeira abertura. Os demais parâmetros seguem seu fluxo atual.

## Pesquisa de mercado

Em **Decisões → Mercado e preços**, escolha o produto e a praça. O mapa alterna entre teto público, frete por viagem e demanda estimada das pesquisas compradas. As fichas com distância, teto e frete-base permitem comparar até três praças para o mesmo lote.

O cenário de disputa usa duas ofertas fictícias de volume igual ao da equipe para visualizar o efeito do preço na alocação. A faixa baixa, central ou alta de uma pesquisa contratada pode substituir o teto público na simulação. O preço e a quantidade registrados permanecem disponíveis no formulário.

O CEO contrata uma pesquisa por praça e rodada. O preço inicial sugerido é R$ 6.500, configurável por turma. A confirmação debita o caixa em uma transação com a liberação do relatório. A equipe inteira pode consultar o relatório. Ele reaparece em **Distribuição** e **Revisão** ao consultar uma rodada encerrada. A aquisição entra no DRE da rodada e não é reaproveitada nem conta como submissão.

O relatório traz uma faixa para A, B e C e o histórico mais recente com pelo menos três equipes vendedoras da turma. O preço histórico é ponderado pelas unidades vendidas. A projeção considera o teto público, eventos de demanda anunciados e, quando houver, vendas históricas. O teto ajustado é o limite superior. A faixa parte de 80% do menor valor entre o teto ajustado e o volume do histórico elegível, ou de 80% do teto sem histórico. Ao simular a própria oferta, a participação é editável e começa em 25%. A contribuição estimada desconta insumos das unidades vendidas, frete do lote e pesquisa. Os parâmetros são de piloto.

## Pessoas

Em **Investimentos**, a equipe consulta a capacidade disponível e a trajetória de satisfação. O índice de partida é 72. A rodada avalia a linha mais carregada entre as que operaram. O tempo planejado é comparado com os minutos de máquinas e operadores disponíveis, antes do efeito do índice. Carga moderada pode elevar a satisfação em 2 pontos. Acima de 85%, a perda cresce até 6 pontos a 100%. Sem produção, a carga é neutra.

O CEO pode contratar um treinamento por R$ 12.000 em cada rodada. Ele eleva o índice em 5 pontos no fechamento. Na rodada seguinte, abaixo de 70, o índice reduz a capacidade proporcionalmente, limitado a 10%. O índice fica entre 0 e 100. O ranking continua usando os eixos do §12. A satisfação dos funcionários afeta o resultado por meio da capacidade.

## Armazenagem eficiente

A aquisição única por equipe custa R$ 24.000. A partir da rodada seguinte, o projeto reduz em 15% a taxa de armazenagem de A e C e cobra manutenção de R$ 1.000 por rodada ativa. A taxa base continua em 2%. A tela de investimento estima a economia com o estoque atual, o prazo simples de retorno e o saldo acumulado. A compra registra desembolso e despesa de aquisição na mesma rodada. A manutenção e a economia são registradas separadamente quando ocorrem.

Treinamento e projeto são investimentos opcionais feitos pelo CEO. Entram na revisão da rodada e exigem submissão para que a equipe cumpra o §11.2. Uma falta ou um reprocessamento não repete as contratações. O preço dos insumos, a perecibilidade, as regras de transporte e a exigência de operadores seguem os §§6, 7, 9, 13 e 14.

## Acompanhamento e calibração

O Game Master escolhe a turma em **Gerenciamento do jogo**. Durante a rodada, acompanha as submissões e o prazo. Depois do fechamento, consulta pesquisas por praça e rodada, vendas agregadas, gasto médio, cobertura da faixa, satisfação, treinamento e o resultado da armazenagem por equipe. A cobertura compara a faixa com o teto efetivo do motor após os eventos, porque vendas realizadas também dependem da oferta. O DRE e a exportação Excel detalham as rubricas novas.

As áreas **Mapa e pesquisas** e **Resultados** separam o mercado da operação de cada equipe. O gráfico de resultado líquido usa um eixo central para distinguir os valores positivos dos prejuízos. Na fábrica e em Produção, as barras comparam o volume planejado com a capacidade disponível da linha.

O ensaio automatizado `app.tests.test_piloto_turma` usa cinco equipes e cinco rodadas. Professor e equipes passam pelas rotas normais, enquanto o teste controla o relógio e fixa a demanda de um mercado para observar a concorrência. A calibração dos parâmetros com alunos continua sendo uma etapa do piloto.
