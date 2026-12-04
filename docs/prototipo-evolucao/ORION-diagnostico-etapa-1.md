# ORION · Diagnóstico e sistema visual — etapa 1

**Escopo desta entrega:** protótipo navegável do painel geral do jogador. Não implementa os módulos optativos nem altera regras, persistência, permissões, pontuação, prazos ou cálculos existentes.

**Protótipo:** [Painel geral](painel-geral.html) · [Proposta de evolução](ORION-proposta-de-evolucao.md) · [Protótipo amplo preexistente](ORION-prototipo.html)

## 1. Diagnóstico da aplicação existente

A branch recebida é um projeto Django; não é uma aplicação Next.js. A interface de jogador e professor compartilha o layout, mas renderiza navegação e conteúdo conforme o perfil. O painel já contém dados vindos do servidor, controles de rodada, estado da submissão, indicadores e ligações para o fluxo de decisão. A proposta visual deve ser uma camada de apresentação, não uma substituição dessa fonte de dados.

### Arquitetura observada

| Área | Implementação atual | Nota de preservação |
|---|---|---|
| Layout e navegação | `simulador_operacional/app/templates/base.html` | Separação de menus `user.is_staff` e jogador; alternância de tema, contagem regressiva, boletins e links existentes. |
| Painel geral | `simulador_operacional/app/templates/painel_grupo.html` | Estado sem grupo, filtro de rodada, fábrica, caixa/carga, KPIs, indicadores, mapa/lista por praça, gráfico financeiro, oferta, avisos e acesso às decisões. |
| Decisões | Mesmo template, no modo `somente_decisoes`, com `partials/` e forms | Fluxo Compra → Produção → Mercado e preços → Investimentos → Revisão; âncoras e navegação por teclado; submissão continua sendo ação de servidor e restrita ao CEO. |
| Componentes visuais | `simulador_operacional/app/templates/partials/` | Mapas, plantas, fichas, impactos, catálogo, pesquisas e decisões são componentes compartilhados. |
| Tema e componentes | `static/css/styles.css` | Tokens dark/light, navegação, estados, formulários, acessibilidade, gráficos e estilos compartilhados. |
| Áreas de jogo | `static/css/areas_jogo.css` | Planta acionável, colunas de operação, mercado, formulários e layouts responsivos. |
| Interações globais | `static/js/theme.js` | Tema, menu móvel, menus de staff, fluxo de decisão, prazo, estado do boletim e vínculo entre mapa/lista. |
| Rascunho offline | `static/js/rascunho.js` | Rascunhos locais; isso não equivale a envio oficial. Não alterar neste protótipo. |
| Gráficos | `static/js/charts.js` e Chart.js empacotado | Cores derivadas dos tokens e fallback textual; relatórios continuam em suas rotas atuais. |
| Conteúdo de fábrica | `static/img/orion-fabrica.png` | Arte existente, reutilizada sem recriação. |
| Geografia | `static/img/orion-mapa-distribuicao.svg`, `app/geografia.py` | Mapa e pontos oficiais existentes; este painel conceitual não cria novas fronteiras nem substitui os dados geográficos. |

### Mapa de telas e rotas atuais

As rotas abaixo foram verificadas em `simulador_operacional/app/urls.py`. São referências da aplicação existente, não telas reconstruídas nesta etapa.

- **Acesso e apoio:** início (`home`), login/logout, cadastro, recuperação de senha, ajuda e feedback.
- **Jogador:** painel (`painel_grupo`), decisões (`decisoes_rodada`), relatórios financeiros (`relatorios`), comparativos (`relatorios_comparativos`), ranking (`ranking`), encerramento (`encerramento_rodada`), avaliação e exportações.
- **Professor/administração:** gerenciamento (`gerenciamento_jogo`), abrir rodada, grupos e edição, configuração do jogo e assistente, relatórios, comparativos, ranking, avaliação docente e jobs.
- **Serviços/API:** pesquisa de mercado, treinamento, infraestrutura, investimentos, tokens, APIs de ranking e documentação Swagger.

O painel geral mantém o papel de resumo e ponto de entrada. Relatórios, ranking, encerramento, configuração e as telas de professor permanecem acessíveis nas rotas e menus atuais; não são simulados como novas páginas aqui.

### Fluxos e limites

1. O servidor decide perfil, grupo, rodada, dados, elegibilidade e permissões.
2. O painel apresenta situação da fábrica e resultados já publicados, quando existem.
3. A pessoa navega para as decisões da rodada; a navegação por etapas e os formulários existentes seguem sendo responsáveis pelo planejamento.
4. O CEO realiza a submissão oficial no servidor. Rascunho, preview e disponibilidade offline nunca são apresentados como submissão concluída.
5. Resultados e ranking são leitura de rodadas publicadas; dados indisponíveis precisam continuar explicitamente indisponíveis.

**Fora de escopo:** novas regras econômicas, contratação/compra simulada, alteração de estoque, envio real, acesso a dados de equipes concorrentes antes do fechamento, novas métricas pedagógicas, novas rotas Django, persistência e integração externa.

## 2. Sistema visual proposto

Direção alinhada à identidade ORION já documentada: **console de operações em azul-noturno, aço e ciano**, com dourado reservado a avisos e foco. A cena original da fábrica é o elemento de assinatura; o entorno é contido para preservar a leitura das decisões.

### Tokens do protótipo

| Token | Valor | Uso |
|---|---|---|
| Fundo | `#081321` | Fundo geral. |
| Superfície | `#102033` | Painéis e navegação. |
| Linha | `#2C4259` com transparência do texto | Contornos e separadores. |
| Texto | `#EDF5FF` | Texto principal e números. |
| Texto secundário | `#ADC1D7` | Contexto, descrições e metadados. |
| Ação | `#79DBFF` | Ação primária, seleção e barras de capacidade. |
| Destaque | `#F1C179` | Boletim, prazo/estado e ranking; não é cor decorativa. |

A paleta deriva do protótipo e da proposta existentes. O app real já tem tokens mais completos e tema claro/escuro em `styles.css`; esta página isolada oferece um alternador local de tema escuro/claro, sem alterar o seletor do app.

### Tipografia, composição e componentes

- Uma família sans-serif de sistema para interface e uma mono para números, quantidades e caixa; fontes locais do sistema evitam dependência de rede.
- Navegação lateral persistente em telas largas; recolhida por botão acessível no celular.
- Barra de rodada no topo; contexto da equipe, estado aberto e prazo não se misturam com dados financeiros.
- Hierarquia: fábrica e boletim → recursos/carga → indicadores → praça e resultado publicado → ranking e atividade → entrada para decisões.
- Grid elástico com colunas que empilham em telas menores; cartões de baixa ênfase e separadores finos, sem deslocar o foco da planta.
- Imagens existentes com texto alternativo; ações de zona também aparecem em lista textual, além de pontos clicáveis sobre a imagem.
- Valores de barras têm rótulos de texto e não dependem somente da cor. Estados usam texto explícito.
- Foco visível, alvo interativo mínimo próximo de 44 px, link para pular ao conteúdo e `prefers-reduced-motion` respeitado.

### Comportamentos do protótipo

- Menu reduzido expande/recolhe no celular e expõe seu estado por `aria-expanded`.
- Links de navegação e áreas da fábrica levam às secções correspondentes do painel.
- Alternador local permite visualizar os temas claro e escuro sem persistir configuração.
- Seleção de praça atualiza o estado do botão e o texto acessível; percentuais são demonstrativos.
- O CTA principal leva à área de conferência ilustrativa; não envia formulários.
- Entrada sutil e escalonada dos painéis; respeita `prefers-reduced-motion`.
- Os números, equipe e exemplos de status são **fictícios** e sempre identificados como demonstração.
- Não há pedidos de rede, dependência JavaScript de terceiros, gravação de decisões ou chamada a endpoints.

## 3. Arquivos alterados nesta etapa

- `docs/prototipo-evolucao/painel-geral.html` — protótipo isolado e responsivo; reutiliza `orion-emblem.png`, `orion-logo-horizontal.png`, `orion-fabrica.png` e `orion-mapa-distribuicao.svg`.
- `docs/prototipo-evolucao/ORION-diagnostico-etapa-1.md` — inventário da base, rotas e limites da etapa, mais tokens e critérios visuais.
- `docs/prototipo-evolucao/telas-para-aprovacao.html` — galeria navegável de 34 telas de jogador e professor, com dados demonstrativos e interações sem persistência.

Nenhum template, rota, modelo, serviço, dado, permissão ou folha global da aplicação foi alterado. A branch `main` remota não é alvo desta entrega.

## 4. Execução e verificação

O comando `python simulador_operacional/manage.py check` não pôde iniciar: o ambiente não tem Django instalado (`ModuleNotFoundError: No module named 'django'`). Como alternativa segura, esta etapa foi entregue como HTML estático isolado na pasta de documentação. Para servir as imagens locais, abra-o por um servidor HTTP estático a partir da raiz do repositório ou visualize-o no preview configurado; não exige Django e não deve ser confundido com uma rota de produção.

**Critérios de aceite:** painel visível em desktop e celular; navegação interna funcional; arte local carregada; ações primárias sem efeito colateral; cópia e interface em português; menu móvel operável por teclado; nenhuma mudança à lógica existente. Dados reais e execução do aplicativo Django exigem um ambiente com as dependências do projeto e validação própria antes da integração.
