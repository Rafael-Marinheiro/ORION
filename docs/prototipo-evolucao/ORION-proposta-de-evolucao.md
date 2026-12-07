# ORION · Proposta de evolução da próxima turma

**Versão para revisão** · Base auditada: código `ee60497` (referência local da `main` do GitHub), guia de implementação e documentos Word originais §6, §7, §9, §11, §13 e §14. Decisões posteriores registradas em `docs/RATIFICACOES_PENDENTES.md`. [Abrir protótipo](ORION-prototipo.html) · [Revisar telas antes da integração](telas-para-aprovacao.html) · [Catálogo de aprimoramentos (proposta)](aprimoramentos/index.html)

## Objetivo

Fazer o aluno administrar uma fábrica reconhecível e explicar, no fechamento, por que uma decisão alterou volume, margem ou capacidade. O ciclo continua sendo **Compra → Produção → Distribuição e preço → Investimentos → Conferência**. O mapa da fábrica é uma entrada para esse fluxo. O professor configura o cenário e usa o relatório para discutir escolhas e consequências.

| Capacidade | Experiência proposta | Sucesso no piloto |
|---|---|---|
| Catálogo | Consultar ficha do produto ou insumo dentro da decisão | O aluno identifica o insumo limitante e o risco de validade |
| Mercado | Editar preço por produto e cidade, explorar cenários e ler o resultado | O aluno relaciona posição de preço, estoque, volume e margem |
| Pesquisa de mercado | Comprar leitura da procura local antes de decidir o preço e o volume | A equipe pesa o custo da informação contra o risco da oferta |
| Pessoas | Acompanhar satisfação agregada e avaliar treinamento/carga | O aluno identifica o custo de manter a linha perto do limite |
| Infraestrutura | Comparar desembolso, custo recorrente e ganho condicionado ao uso | O aluno escolhe considerando o prazo restante da partida |
| Interface do jogo | Entrar pela fábrica, receber boletim e conferir decisões | O aluno conclui o fluxo no computador e no celular |
| Acompanhamento docente | Ver entregas, alertas operacionais e gráficos de rodadas encerradas | O professor identifica turmas em atraso e explica o desempenho no fechamento |

## 1. O que já existe e onde atualizar a documentação

Os Word continuam como fonte das regras originais. O próximo passo documental é registrar decisões posteriores com data, responsável, evidência, seções afetadas e status. Divergência entre documentos e código não equivale a uma nova decisão aprovada.

| Tema | Evidência e estado | Atualização sugerida |
|---|---|---|
| Composição de produtos | Tabela do §6.1 traz kg por unidade e coincide com `seed_dados_base.py`. §13.1 usa combinações diferentes em “unidades”. | Ratificar §6.1 como tabela canônica e referenciá-la no §13. Manter §13 para tempos e capacidade. |
| Preço e concorrência | §9.2c prevê preço relativo. `fechar_rodadas.py` calcula a média do conjunto de envios por cidade e produto, e usa `peso × quantidade × fator de marketing`. Empate em 0% recebe peso 2 no código; o Word sobrepõe 0% entre duas faixas. | Enumerar limites sem sobreposição e registrar explicitamente média, peso comercial, critérios de arredondamento e redistribuição. Verificar com teste antes de ratificar qualquer mudança no algoritmo. |
| Investimentos atuais | §14 já define máquinas, RH, marketing e aplicação. A tabela §4.5 do guia marca o custo da máquina como não verificado, mas o commit `bd9d883` fixa os R$ 8.000 previstos no §14.2.4. | Corrigir a matriz do guia e ligar à implementação e ao teste correspondente. Conferir se todas as notas do §14 usam a mesma versão. |
| Eventos | O guia §4.6 ainda descreve os seis eventos originais com seus pesos e um fluxo anterior. Há decisões posteriores e o código do commit `73319bc` traz equiprobabilidade entre elegíveis, intervalo contra repetição, evento único por jogo e 30% para evento duplo. | Consolidar §8, RN-10 e guia com as condições exatas do sorteio e da intervenção manual. Confirmar como cada regra combina com as demais. |
| Satisfação e infraestrutura | O §14 prevê quadro de operadores e expansão de máquinas. Os dois módulos propostos abaixo introduzem novas consequências. | Criar adendo versionado para regras experimentais, com valores de piloto identificados como tais. |

Recomendo sincronizar primeiro esses pontos e manter uma única tabela de rastreabilidade **regra → decisão → código/teste → texto de ajuda**. A partir daí, cada mudança aprovada termina com o guia, a Ajuda e o histórico da versão atualizados na mesma entrega.

## 2. Catálogo de produtos e matérias-primas

Os nomes comerciais são propostas fictícias. Cada ficha mantém seu código A/B/C ou MP1–MP4, e lê receita, peso, validade, tempo, preço vigente e fornecedor do cenário. A descrição serve ao contexto visual e à tomada de decisão.

| Produto | Nome e descrição propostos | Receita §6.1 em kg por unidade | Implicação no jogo |
|---|---|---|---|
| A | **Módulo Atlas**. Módulo de montagem industrial para reposição e integração em linha. | MP1 120 · MP2 40 · MP3 60 · MP4 80 | 300 kg, 2 min, não perecível. Insumos de referência R$ 2.260/un. |
| B | **Composto Brisa**. Lote de composto de processo com janela curta de uso. | MP1 360 · MP2 160 · MP3 110 | 630 kg, 4 min, vence no fechamento da própria rodada conforme regra atual. Insumos R$ 2.840/un. |
| C | **Conjunto Cobalto**. Conjunto estrutural pesado para instalações industriais. | MP1 280 · MP2 280 · MP4 90 | 650 kg, 5 min, não perecível. Insumos R$ 3.730/un. Frete e capital imobilizado pesam na escolha. |

| Insumo | Descrição proposta | Preço inicial / kg · praças fornecedoras |
|---|---|---|
| MP1 | **Liga-base** para os três produtos | R$ 3,00 · Fortaleza, Maceió |
| MP2 | **Matriz técnica** para compor e estabilizar lotes de A, B e C | R$ 5,50 · Recife, Porto Alegre |
| MP3 | **Aditivo de processo** usado nos produtos A e B | R$ 8,00 · Rio de Janeiro, Aracaju, Belém |
| MP4 | **Reforço estrutural** aplicado a A e C | R$ 15,00 · São Paulo, João Pessoa, Goiânia |

Na compra, mostrar disponibilidade, fornecedores, custo e chegada D+1. Na produção, dar acesso à ficha sem perder o rascunho e identificar o insumo que limita a quantidade. Os custos de referência da tabela incluem apenas matérias-primas.

## 3. Preço de venda e concorrência

**Primeira entrega recomendada.** Dar destaque à precificação já existente em Distribuição. O aluno edita uma oferta por cidade e produto, com preço unitário e quantidade. A tela exibe custo direto de referência, frete, saldo disponível, demanda da praça e dados publicados de rodadas encerradas, quando disponíveis. Antes do fechamento, usar intervalos e hipóteses claramente identificados. Após fechar, mostrar preço próprio, referência agregada da turma, unidades enviadas/vendidas, participação, sobra e contribuição direta. No cenário de turma pequena, ocultar a média dos rivais se ela identificar uma oferta privada. O ranking segue com os cinco eixos atuais.

**Motor de referência.** Preservar a curva existente no piloto. A diferença percentual do preço em relação à média tem pesos 5 (≤ −20%), 3 (até −10%), 2 (até 0%), 1 (até +10%) e 0,5 (acima de +10%). O peso multiplica a quantidade ofertada e o fator de marketing daquela cidade. O fechamento limita a venda ao estoque expedido e à demanda ajustada da praça e redistribui sobras de alocação. Nenhuma venda depende da ordem de clique dos alunos. Verificar especificamente se envios fracionados da mesma equipe entram mais de uma vez na média e se o último desempate depende da ordem de leitura. Se houver distorção, propor uma única oferta efetiva por equipe/produto/praça ou agregar antes do cálculo, com decisão registrada. Não impor preço mínimo de rentabilidade: alertar sobre margem negativa e validar valor positivo.

**Exemplo didático.** Três equipes ofertam 450 un cada em uma praça com demanda ajustada de 900 un. Preços de R$ 3.200, R$ 3.400 e R$ 3.800, sem marketing, geram média de R$ 3.466,67, pesos 2/2/1 e vendas de 360/360/180 un. A primeira equipe tem 40% das unidades vendidas. Com custo direto ilustrativo de R$ 2.600/un vendida e frete total de R$ 45 mil, a contribuição simplificada é R$ 171 mil. Essa estimativa não substitui a DRE e não inclui folha, armazenagem ou perdas.

### 3.1 Pesquisa de mercado paga

**Proposta de piloto.** A equipe pode comprar, durante a rodada aberta, um relatório para uma cidade. Um relatório cobre A, B e C. No protótipo custa **R$ 6.500 por praça**, preço inicial para calibração. O professor habilita a modalidade por turma e fixa o preço antes de iniciar o jogo. Todas as equipes recebem o mesmo relatório para a mesma praça e rodada. O valor e o conteúdo prometido aparecem antes da confirmação.

O relatório traz uma faixa de demanda estimada por produto, unidades vendidas e preço médio agregado de rodadas já publicadas, além do impacto conhecido de um evento sobre a praça quando esse efeito puder ser divulgado. Informar a rodada de referência, o que é projeção, e se o histórico tem amostra insuficiente. A previsão V1 pode usar bandas parametrizadas em torno de um sinal derivado da demanda histórica e dos eventos públicos. Validar as bandas antes do piloto. A informação em falta aparece como **indisponível**. Custo de frete, fornecedores e dados públicos do cenário continuam acessíveis gratuitamente. O relatório não usa preços, estoques, rascunhos, ofertas ou estratégias privadas dos rivais na rodada aberta. O conteúdo da pesquisa complementa a política de sigilo descrita no guia §4.1 e decisão D9.6.

**Momento contábil.** O CEO compra explicitamente com saldo suficiente e antes do prazo. O débito e a liberação do relatório ocorrem na mesma transação. O acesso é compartilhado pelos membros do grupo. A chave única é turma, equipe, rodada e cidade. Reabrir o relatório, recarregar ou reenviar a solicitação não cobra novamente. Registrar a despesa de pesquisa separadamente no fechamento e na DRE, sem duplicar a saída de caixa. A compra não registra submissão da rodada e não deve ser repetida pela regra de reaproveitamento de decisões. Esse novo comportamento requer atualização dos §§9, 11 e 14.

**Medição.** Acompanhar aquisições por rodada e praça, gasto médio por equipe e a cobertura da faixa estimada (% dos mercados pesquisados em que a demanda realizada ficou dentro da faixa). Analisar contribuição e sobra das equipes que compram ou não em cenários comparáveis. A associação não comprova efeito causal: para validar o valor da pesquisa, comparar ofertas equivalentes em cenários similares com e sem informação adicional, sempre contabilizando o custo. Não pontuar a compra automaticamente.

**Mapa de decisão.** Reutilizar a malha estadual já usada no painel do ORION, os pontos da projeção de `app/geografia.py` e as dez praças oficiais do §9.1. A seleção no mapa e no campo de município atualiza a mesma oferta. A ficha pública mostra o teto por produto, a distância rodoviária desde Natal e se a pesquisa já foi contratada. A linha no mapa é indicativa do destino. O mapa distingue as praças pesquisadas e abre o relatório correspondente após a confirmação. Filtro e ficha textuais dão acesso equivalente em telas pequenas e por teclado. O painel docente usa a mesma geografia e mantém distância e teto públicos durante a rodada. Nas rodadas encerradas, o professor vê contagem de pesquisas e vendas agregadas da turma por praça, com estado sem dados.

No modelo visual, a malha mantém os contornos estaduais e é reprojetada com norte para cima. As cidades próximas no litoral têm rótulos deslocados e linhas-guia até seus pontos. Nomes completos aparecem quando há largura disponível. Em telas estreitas, apenas nomes longos são abreviados. Natal tem marcador próprio e um traçado esquemático liga a origem à praça selecionada. A camada tem legenda com as faixas numéricas e o mapa indica seleção, comparação e pesquisa contratada.

**Comparação antes da compra.** Alternar a camada entre teto público de demanda, custo por viagem ou hipótese central das pesquisas contratadas. O seletor e a ficha trazem os valores em texto. Manter até três praças lado a lado para o mesmo lote e produto, com distância, teto, frete e faixa estudada apenas nas praças pagas. O frete do lote usa a regra vigente do ORION: arredondar peso total para cima em caminhões de 12 t; cobrar, por viagem, R$ 5/km mais R$ 500 de carga e descarga. Exemplo: 450 unidades de Atlas pesam 135 t e exigem 12 viagens. O frete estimado é R$ 23.400 para Recife ou R$ 16.860 para João Pessoa.

**Relatório acionável.** Após contratar, comparar a faixa por produto com o histórico da praça: unidades comercializadas pelo conjunto da turma e preço realizado médio ponderado pelas unidades vendidas, por rodada publicada. No piloto, suprimir ambos quando a amostra tiver menos de três equipes com venda. Separar a faixa estimada do teto público e das vendas históricas. Para o preço e lote informados pela equipe, mostrar procura, unidades que o cenário simula vender e contribuição direta nas hipóteses baixa, central e alta. A contribuição da pesquisa desconta também o custo fixo da aquisição. É possível aplicar a hipótese de procura ao simulador sem reescrever o preço ou a quantidade escolhidos. Ao mudar de cidade ou produto, o simulador retorna à hipótese padrão. A simulação não substitui o fechamento nem usa ofertas rivais reais.

## 4. Satisfação dos funcionários

**Experimento optativo, por turma.** Medir a satisfação agregada dos funcionários em um índice de 0 a 100, com histórico e fatores visíveis. O indicador não muda diretamente o ranking e é distinto do eixo **Satisfação da Demanda** do §12. No exemplo, a equipe parte de 72.

A carga considera a linha mais ocupada, calculada como minutos planejados válidos divididos pelos minutos nominais de máquinas e operadores disponíveis, antes do efeito do próprio índice. Isso evita mascarar uma linha sobrecarregada com a ociosidade de outra. Na aplicação, usar o plano validado no fechamento ou apresentar a mudança do cálculo quando a decisão for reaproveitada. Se a equipe não operar, o ajuste de carga é zero.

| Carga da linha mais ocupada | Efeito sobre a satisfação |
|---|---|
| 0% a 50% | 0 ponto. Uma operação mínima não gera bônus. |
| Mais de 50% e menos de 65% | Recuperação gradual de 0 a +2 pontos. |
| 65% a 80% | +2 pontos. |
| Mais de 80% até 85% | Recuperação diminui de +2 até 0. |
| Mais de 85% | Perda cresce até −6 pontos a 100%. |

Treinamento custa **R$ 12 mil** no exemplo e soma **5 pontos**, no máximo uma vez por equipe e rodada. A equipe pode treinar mesmo sem produzir; nesse caso assume o custo e recebe somente o efeito do treinamento. Satisfação final = valor anterior + ajuste de carga + treinamento, limitada a 0–100. A rodada registra os componentes da variação. Com carga de 100%, partir de 72 leva a 66 sem treinamento ou a 71 com treinamento. Com carga de 75% sem treinamento, vai a 74. Os parâmetros são hipóteses para o piloto, incluindo o custo frente à vantagem operacional.

Na rodada seguinte, usar a satisfação anterior para aplicar uma redução de até 10% nos minutos disponíveis. Fator = `1 − 0,10 × limitar((70 − satisfação)/30, 0, 1)`. Ex.: índice 55 disponibiliza 95% dos minutos. A partir de 70 a capacidade fica em 100%. Assim, o efeito não entra em ciclo com a produção da própria rodada. Folha e exigência de dois operadores por máquina seguem suas regras. Afastamentos de eventos agem na disponibilidade de mão de obra antes desse ajuste. Validar no piloto se o desconto combinado é pedagógico e evitar penalidade financeira extra pelo mesmo indicador.

## 5. Melhorias de infraestrutura

### Projetos por setor no módulo opcional

| Projeto | Investimento inicial | Capacidade do setor | Medição após ativação |
|---|---:|---|---|
| Frota ampliada | R$ 48.000 | 12.000 → 18.000 kg por viagem | Viagens são arredondadas para cima. A capacidade vale no frete de compra, na expedição e no cálculo das viagens com desconto de retorno. |
| Armazém ampliado | R$ 24.000 | 240.000 → 360.000 kg de armazenagem interna | Desconto de 15% na taxa de A e C dentro do armazém da fábrica. Excedente e estoque das praças pagam a taxa padrão. Manutenção de R$ 1.000 por rodada ativa. |
| Linhas automatizadas | R$ 60.000 | 100% → 115% da capacidade nominal das máquinas com operadores | O ganho representa menos tempo improdutivo. Máquinas, quadro de funcionários e tempo de referência do §13 permanecem registrados. O volume permitido combina a automação com a disponibilidade de operadores e o efeito de satisfação. |

Os valores dos novos projetos são parâmetros iniciais do piloto. A turma precisa habilitar Infraestrutura. Cada equipe pode contratar um projeto por setor. O débito ocorre na contratação, e a capacidade entra na rodada seguinte. A fábrica destaca a área já ampliada com seu nome e sua capacidade. A aquisição aparece entre as decisões da rodada e em uma linha própria do DRE. O fechamento contabiliza ganhos e custos da vigência de cada projeto.

Ex.: 800 unidades de A elegíveis × R$ 45,20 × 15% = R$ 5.424 de economia bruta. O ganho líquido é R$ 4.424/rodada após manutenção. O retorno simples é de 5,43 rodadas ativas, ou 6 rodadas completas se o estoque se mantiver. Com estoque zero, o ganho líquido é −R$ 1 mil por rodada. A tela deve avisar quando o prazo restante não alcança o retorno calculado. Esse aviso não bloqueia o investimento. Manutenção preventiva e melhorias de expedição ficam para depois do primeiro piloto para evitar sobreposição de bônus.

## 6. Medição e critérios para o piloto

Metas iniciais de avaliação, sem valor normativo. Rodar um cenário com cinco equipes e cinco rodadas e comparar o motor atual com o cenário piloto a partir de ofertas equivalentes. Fazer uma sessão guiada e outra com tarefas sem explicação prévia.

| Indicador | Cálculo ou coleta | Critério inicial |
|---|---|---|
| Participação por praça/produto | Vendas da equipe ÷ vendas totais do mesmo mercado | Soma ≈ 100% quando há vendas. Sem vendas, exibido como indisponível. |
| Ocupação da demanda | Unidades vendidas no mercado ÷ demanda ajustada | Nunca acima de 100%. Sem demanda, indisponível. |
| Contribuição direta | Receita − custo direto atribuído às unidades vendidas − frete | Aceitar valores negativos e reconciliar com as linhas correspondentes da DRE. |
| Satisfação e capacidade | Série do índice, fatores da variação e minutos brutos/efetivos | Cada variação explicada. Índice entre 0 e 100 e redução de capacidade até 10%. |
| Retorno do projeto | Economia realizada − custos iniciais e recorrentes acumulados | Ganhos e custos batem com o fechamento. Prazo estimado só aparece com ganho líquido positivo. |
| Aprendizagem | Tarefa de justificar preço e investimento após o fechamento | Meta inicial: 80% dos participantes citam corretamente dois fatores e a evidência na tela. |
| Usabilidade | Tarefas roteirizadas de consultar um item, montar oferta e conferir submissão | Meta inicial: 80% completam sem ajuda. Sem rolagem horizontal a 360 px, navegação por teclado e feedback textual. |

Casos para a validação: preço igual, limites exatos da curva, ofertas esgotadas, excesso de oferta, preço abaixo do custo, rodada sem venda, escassez, armazenamento zero, treinamento sem operação, mudança de rodada, reprocessamento sem duplicar débitos, duas turmas isoladas e concorrentes ocultos durante a decisão. Avaliar se uma estratégia vence em quase todos os cenários. Se acontecer, revisar valores antes de ativar os módulos optativos em aula.

## 7. Fluxo de decisões e gráficos

1. **Fábrica.** Cena isométrica com áreas acionáveis e indicadores persistentemente legíveis. Menu lateral no desktop e navegação compacta no celular. Boletim destaca riscos e liga a área onde o aluno pode agir.
2. **Catálogo.** Alternar produtos e matérias-primas. Fichas trazem utilidade, composição, fornecedor e validade, com atenção reforçada no produto B.
3. **Decisões da rodada.** Passar por Compra, Produção, Distribuição e preço, Investimentos e Conferência. A barra indica o passo atual e o que falta revisar. Compra mostra frete e recebimento na próxima rodada. Produção compara consumo com estoque disponível. Distribuição cruza a produção planejada e o estoque com preço, destino e demanda. Pesquisa é opcional dentro de Distribuição. Em Investimentos, o aluno revisa pessoas e infraestrutura no mesmo passo. Um passo pode ser revisado sem planejar nova ação, e a conferência deve dizer o que ficará sem alteração ou sem decisão conforme a regra da rodada.
4. **Conferência.** Mostrar compras, produção, ofertas, treinamentos, projetos e pesquisas já pagas, bem como erros ou dependências inválidas. A partir da revisão é possível voltar para corrigir um passo. Se um dado anterior mudar e afetar passos posteriores, sinalizar que precisam de nova revisão. O usuário vê a diferença entre rascunho, entregue e rodada encerrada. O CEO envia uma única submissão válida; demais membros consultam e revisam conforme as permissões atuais. Sem conexão ou após o prazo, a interface não simula envio oficial. Rodadas encerradas oferecem o resumo em modo de leitura. Referências: §10, RN-03/§5 e §11.

| Tela | Gráfico e unidade | Qual decisão ajuda a tomar |
|---|---|---|
| Fábrica / Produção | Barras de capacidade por linha (%) e uso do insumo limitante (kg) | Identificar o gargalo antes de planejar quantidade |
| Mercado / Pesquisa | Vendas estimadas por equipe fictícia no cenário e barras de intervalo por produto (un.) após contratar | Comparar preço, participação e risco de sobra sem conhecer ofertas reais privadas |
| Pessoas | Histórico e projeção da satisfação (0–100) | Entender o efeito de carga e treinamento |
| Infraestrutura | Saldo acumulado por rodada (R$) partindo de zero, incluindo despesas | Ver quando a melhoria retorna o investimento, se retornar |
| Professor | Entregas no prazo (contagem e proporção); resultado por grupo com eixo zero (R$); uso da pesquisa por rodada (contagem) | Intervir antes do fechamento e conversar sobre diferenças de estratégia depois |
| Resultados | Linhas de receita, custo e lucro/prejuízo (R$), composição do custo e barras divergentes por equipe | Separar crescimento de receita de aumento de lucro e identificar o peso dos custos |
| Ranking | Linhas de posição por rodada encerrada, com 1º no topo | Ler a evolução competitiva e separar a pontuação multicritério do resultado financeiro isolado |

Todo gráfico acompanha rótulos textuais, unidade, período, origem e estado quando não há dados. Distinguir projeções de valores fechados. Nos gráficos financeiros, perdas ficam à esquerda ou abaixo do zero, com sinal explícito. Azul/ciano identifica a série de interesse e dourado discreto marca a rodada atual ou o item em foco.

## 8. Painel do professor

Evoluir a tela de **Gerenciamento do Jogo** e reutilizar o filtro de turma e rodada. O Word §10 separa acessos por perfil e o §15.4.c prevê participação, submissão no prazo e variação de desempenho. Manter o painel orientado à ação:

- **Durante a rodada**, ver prazo e status por equipe (entregue, em rascunho ou sem registro), sem ver o conteúdo dos rascunhos e das ofertas. Destacar prazo vencido ainda pendente de processamento e o estado do fechamento. Distinguir ausência de atividade de um grupo sem acesso/offline quando houver evidência para isso. O protótipo usa estados fictícios e apresenta a contagem de entregas.
- **Após o fechamento**, ver resultado líquido, incluindo perdas; participação por rodada; e volume de pesquisas adquiridas. Em desenvolvimento, permitir acesso ao detalhe de cada equipe conforme as permissões do professor, além de tendências de satisfação, efeito de infraestrutura e exportação dos relatórios fechados.
- **Aceitação.** Alternar turmas troca todos os números e listas em conjunto. Rodadas sem dados exibem estado vazio. O índice de entrega divide submissões válidas no prazo pelo número de equipes elegíveis naquela rodada. Controle de acesso e sigilo precisam ter teste no servidor, além dos estados do frontend.

| Tela do Game Master | O que acompanha ou administra |
|---|---|
| Acompanhamento | Estado das submissões, entregas no prazo e avisos de pendência por turma. Depois do fechamento, relatório resumido. |
| Turmas e equipes | Equipes, integrantes, responsáveis e cadastro. O protótipo ilustra a consulta; o ORION já possui gestão de grupos. |
| Mapa e pesquisas | Ficha pública das praças. Após publicação da rodada, estudos contratados e vendas agregadas por praça. |
| Resultados | Lucro/prejuízo por equipe, trajetória da turma e acesso previsto a DRE, comparativos e exportação. |
| Ranking | Pontuação multicritério por turma, trajetória de posições e estado vazio antes da primeira rodada com operação. |
| Configuração e operação | Parâmetros, rodada, prazo, evento e fechamento. O protótipo mostra estados; o ORION tem telas de configuração, gerenciamento e jobs. |

**Avisos.** Para o jogador, o boletim mostra o evento público na fábrica e reaparece na praça afetada em Distribuição. Antes de avançar, destacar falta de estoque, risco de perda quando o preço fica abaixo do custo direto e validade do produto B. Separar aviso informativo de erro que impede prosseguir. Na tela docente, destacar pendências de entrega, prazo expirado ainda não processado e falhas de fechamento quando houver evidência no job. A mensagem deve identificar turma e rodada e indicar onde verificar o problema. No protótipo, o Game Master pode alternar esses estados de exemplo em Configuração e operação. A interface mantém os resultados ocultos até a publicação.

## 9. Protótipo e sequência recomendada

O protótipo local permite percorrer as cinco etapas com um pedido de MP1 e um plano de produção de Atlas, comparar uma oferta num cenário sintético, comprar relatórios das dez praças do mapa, testar treinamento e armazenagem, e visualizar duas turmas como professor. Recife e João Pessoa têm exemplos de histórico publicado. As demais praças usam faixas ilustrativas e exibem ausência de histórico. Os botões simulam decisões e débito na sessão do protótipo.

O modelo combinado preserva do ORION atual a comparação de indicadores com a rodada anterior, a curva financeira com lucro e prejuízo, a composição dos custos e o ranking dedicado com troféus e trajetória. Do protótipo, mantém a fábrica navegável, a pesquisa paga, as projeções de pessoas e infraestrutura, e a conferência do plano. A navegação principal separa Decisões, Resultados e Ranking. O cenário abre na rodada 5, com quatro fechamentos fictícios. A rodada 1 não tem classificação por ser de preparação. As telas Resultados, Ranking e Professor usam valores coerentes para a mesma equipe e rodada.

Sequência proposta para aprovação: **sincronizar documentação → catálogo, fluxo e gráficos-base → pesquisa de mercado e acompanhamento docente → pessoas e infraestrutura optativas → ensaio e calibração com turma**. A primeira entrega preserva o fechamento atual. Mudanças na economia precisam ratificar limites e valores do piloto, tratamento contábil e política de divulgação dos agregados. Estética: azul-noturno, superfícies de aço, ciano para ações e dourado discreto para destaques. Movimento breve e ligado à consequência da ação, com alternativa estática e respeito à preferência de redução de movimento.

As projeções usam dados de demonstração. A calibração e a avaliação com alunos ainda são etapas do piloto.

**Arte da fábrica.** [Imagem](../../static/img/orion-fabrica.png) criada com ImageGen no modo integrado. Prompt usado:

> Use case: stylized-concept. Asset: original landscape environment art for ORION, a Brazilian factory management strategy game. A wide 16:9 elevated isometric three-quarter cutaway of a working factory at blue hour. Clearly distinct production hall left-center (three compact lines of industrial machinery), storage warehouse in the middle-right with pallet racks, truck dispatch dock on the far right. Modest and believable industrial architecture. Crisp hand-painted 3D strategy game aesthetic, cool midnight navy and readable steel blue forms, selective cyan work lights and restrained amber safety lights. Keep floor plan readable and the scene bright enough to see zones, no smoky haze. Entire complex framed on a cohesive dark navy background. No interface, no letters, labels, signage, logos or watermark.
