# ORION · Aprimoramentos — pacote para aprovação visual

Esta pasta contém somente a evolução visual do protótipo ORION, na branch `v0/orion-dashboard-uiux`. O catálogo foi baseado em `data/catalogo.json` e nas instruções do pacote `ORION-v0-Aprimoramentos.zip`.

## Abrir e navegar

Abra `index.html` em um navegador moderno. A tela usa HTML, CSS, JavaScript, JSON, marca e imagens locais; não depende de internet, npm, Next.js ou Django. Alternativamente, sirva esta árvore como arquivos estáticos locais. Não é necessário executar a aplicação Django.

- O painel original segue em [`../painel-geral.html`](../painel-geral.html). A planta da fábrica e o mapa oficial do Brasil não foram substituídos nem alterados.
- A galeria das telas existentes segue em [`../telas-para-aprovacao.html`](../telas-para-aprovacao.html); a decisão de investimentos mantém seus formulários e ganhou apenas um link para este catálogo.
- A entrada “Consultar aprimoramentos” foi acrescentada sob a planta no painel.

## O que a tela demonstra

- 15 cards, em quatro setores (Produção 4, Armazém 4, Expedição 4, Equipe 3), com imagens locais 16:9, pesquisa, filtros de setor/situação e valores de catálogo.
- Fichas com descrição, valor, escopo, condições, custo recorrente, ativação, indicador e histórico explicitamente simulado.
- Confirmação apenas em memória. Itens atuais só mudam o estado local da página; itens “Proposta v2” não debitam caixa, não ativam projeto nem alteram estado. Não há `POST`, endpoint, gravação em `localStorage` ou conexão com a aplicação.
- O seletor “Estado visual de demonstração” abre a mesma página com estados locais endereçáveis (`?state=...`): cenário padrão, saldo insuficiente, módulo Pessoas desabilitado, linha B desabilitada, rodada encerrada, histórico somente leitura, catálogo vazio, carregamento e erro. São estados visuais; não simulam chamadas ou respostas do backend.
- Tema claro/escuro alinhado aos tokens do ORION em `static/css/styles.css`, cards com hierarquia de superfície consistente e campos padronizados; menu móvel, foco visível, teclado e `prefers-reduced-motion`. As opções de linha são derivadas das linhas habilitadas no cenário — a tela não adiciona opções para linhas desabilitadas.

Todos os saldos, equipes, rodadas, estados e históricos da nova tela são fictícios. As artes WebP fornecidas são provisórias, não arte final. Os conceitos PNG do pacote não foram usados como fonte de marca, regra ou geografia.

## Catálogo e distinção de regras

O JSON de origem contém 11 projetos correspondentes às regras vigentes e quatro propostas que não foram ratificadas nem implementadas. Os IDs e campos `legado` a seguir são os mapeamentos de referência fornecidos no catálogo, confrontados com os identificadores encontrados no Django local. A correspondência semântica não deve ser inferida apenas por igualdade de nome:

| ID do catálogo | Campo `legado` | Referência atual no Django | Situação / cuidado |
|---|---|---|---|
| `troca_rapida` | `troca_rapida` | `ProjetoSetorialGrupo.Setor.TROCA_RAPIDA` | Vigente; projeto por linha. |
| `dosagem_inteligente` | `celula` | `ProjetoSetorialGrupo.Setor.CELULA` | **Proposta v2.** `CELULA` existente adiciona máquinas e capacidade com operadores; não é dosagem. Não mapear como equivalência nem alterar receita/peso. |
| `manutencao` | `manutencao` | `ProjetoSetorialGrupo.Setor.MANUTENCAO` | Vigente; depende de eventos estendidos. |
| `producao` | `producao` | `ProjetoSetorialGrupo.Setor.PRODUCAO` e `services/infraestrutura.py` | Vigente; automação geral. |
| `armazenagem_regional` | `estantes` | `ProjetoSetorialGrupo.Setor.ESTANTES` | **Proposta v2.** `ESTANTES` existente amplia armazenagem interna; não é centro regional. Não converter aquisições históricas. |
| `baia_mp` | `baia_mp` | `ProjetoSetorialGrupo.Setor.BAIA_MP` | Vigente; armazenagem de matéria-prima. |
| `inventario` | `inventario` | `ProjetoSetorialGrupo.Setor.INVENTARIO` | Vigente; perdas por quebra na fábrica. |
| `armazenagem` | `armazenagem` | `InfraestruturaArmazenagemGrupo` e `contratar_armazenagem()` em `services/operacao_piloto.py` | Vigente; entidade própria de infraestrutura, separada do enum setorial. |
| `consolidacao` | `consolidacao` | `ProjetoSetorialGrupo.Setor.CONSOLIDACAO` | Vigente; consolidação de envios. |
| `rotas` | `rotas` | `ProjetoSetorialGrupo.Setor.ROTAS` | Vigente; retenção por eventos. |
| `docas` | `docas` | `ProjetoSetorialGrupo.Setor.DOCAS` | Vigente; custo de carga/descarga. |
| `frete` | `frete` | `ProjetoSetorialGrupo.Setor.FRETE` e `services/infraestrutura.py` | Vigente; capacidade de transporte. |
| `capacitacao_tecnica` | `treinamento` | `TreinamentoRodadaGrupo` / `comprar_treinamento()` e `Setor.TREINAMENTO` (`centro_treino`) | **Proposta v2.** O treinamento atual e o projeto de centro de treinamento são registros distintos; o projeto atual altera o efeito de satisfação. Validar IDs e histórico antes de qualquer substituição. |
| `ergonomia` | `ergonomia` | `ProjetoSetorialGrupo.Setor.ERGONOMIA` | Vigente; módulo Pessoas. |
| `valorizacao` | `reserva` | `ProjetoSetorialGrupo.Setor.RESERVA` | **Proposta v2.** `RESERVA` existente realoca operadores; não equivale a bônus de satisfação. Não converter registros antigos. |

As quatro propostas são: **dosagem inteligente** (redução candidata de 5% no consumo, sob validação técnica), **centro de armazenagem regional** (taxa candidata de 2% para 1,5% em estoque A/C elegível por praça), **centro de capacitação técnica** (treinamento candidato de R$ 9.000 com +5 pontos, em contraste com a regra atual) e **programa de valorização profissional** (+2 pontos em condições propostas). O protótipo marca todas com `Proposta v2` e não aplica esses efeitos.

## Plano para uma etapa futura no Codex — não executado

1. Ratificar as quatro propostas e a estratégia de versão por turma antes de tocar em dados; preservar compras, partidas em andamento e relatórios históricos.
2. Revisar os identificadores acima com a implementação ativa, em especial `celula`, `estantes`, `treinamento`/`centro_treino` e `reserva`. Definir mapeamento versionado; não reatribuir silenciosamente os valores históricos.
3. Só depois da aprovação, especificar integração com modelos e serviços existentes, verificações no servidor (turma/módulos, linha habilitada, CEO, rodada, caixa, CSRF, unicidade e ativação D+1) e mensagens acessíveis. Reutilizar o fluxo atual; não criar uma rota a partir deste HTML.
4. Criar testes de regressão para as 11 regras vigentes e testes separados para cada proposta ratificada: saldo, módulo desligado, linha/praça elegível, última rodada, repetição/concorrência da aquisição, efeitos no estoque e custos, DRE, ativação e histórico.
5. Validar os quatro efeitos propostos em partidas completas e cenários limite antes de qualquer habilitação. Para dosagem, validar composição e balanço de massa; para armazenagem, evitar sobreposição de descontos; para capacitação e valorização, validar satisfação, produção efetiva, limites e incentivos.

Nenhum desses passos de implementação ou validação econômica foi executado nesta entrega. Não houve alteração de modelos, serviços, migrações, templates de produção, permissões, endpoints, pontuação ou regras de rodada.

## Arquivos desta revisão

- `index.html`, `app.js`, `catalog-data.js` e `data/catalogo.json`: interface estática e dados locais.
- `assets/*.webp`: 15 artes provisórias fornecidas.
- `../painel-geral.html`: somente link discreto acrescentado abaixo da planta.
- `../telas-para-aprovacao.html`: somente CTA para o catálogo na tela existente de investimentos; formulários e decisões preservados.

A galeria e o painel anteriores não foram reconstruídos. Esta entrega é para aprovação visual na branch de trabalho, sem merge em `main` ou publicação em produção.
