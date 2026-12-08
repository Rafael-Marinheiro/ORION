# Auditoria de telas — pré-publicação em orionsimulador.com.br

Data: 07/12/2026 · Base: `main` @ `a8fe98a` (PR #73 já integrado)
Método: detector Impeccable em 21 telas renderizadas (professor e aluno), varredura
em navegador a 1280×800, 1440×900, 820×1100 e 375×812, nos temas escuro e claro,
leitura de `static/css/` (88 KB), `base.html` e do serviço `melhorias_fabrica.py`.

## Estado das correções — 07/12/2026, mesma data

Este relatório é o diagnóstico. A passada de correção veio depois, no mesmo dia, e
os itens abaixo **já estão corrigidos no repositório**; o texto original de cada um
fica mais adiante, como registro do que foi encontrado.

| Item | Estado | O que foi feito |
|---|---|---|
| P0-1 aviso "Sem conexão" permanente | corrigido | `[hidden] { display: none !important }` em `styles.css` |
| P0-2 11,7 MB de PNG | corrigido | PNG trocados por WebP; `static/img` em 900 KB |
| P0-3 produção sem CSS | corrigido | WhiteNoise + `STATIC_ROOT` + `collectstatic` no `deploy/start.sh` |
| P0-4 laço de redirecionamento atrás de proxy | corrigido | `SECURE_PROXY_SSL_HEADER` e `CSRF_TRUSTED_ORIGINS` |
| P1-1 "antes e depois na planta" ilegível | removido | a exigência foi revogada; os aprimoramentos têm tela própria |
| P1-3 página 403/404/500 do Django | corrigido | `403.html`, `404.html`, `500.html` em português |
| P1-4 salto de heading h1 → h3 | corrigido | `financeiro/relatorios.html` |
| P1-5 eixo fracionário em gráfico vazio | corrigido | `integerY` em `gerenciamento_jogo.html` |
| P1-7 service worker precarrega 1,29 MB | corrigido | emblema fora da lista de precache |
| P2-5 texto funcional a 9px | corrigido | `.o-kpi__unit` com piso de 11px |
| P2-8 botões "Contratar" desalinhados | corrigido | alinhamento ao rodapé do cartão |
| P1-2 módulo de melhorias desligado na demo | coberto | `seed_jogo_simulado` liga os módulos opcionais |

Peso das telas, medido depois: `/` 2,7 MB → **249,5 KB**; `/painel/` ~4 MB →
**399,4 KB**; `/decisoes/` ~6,5 MB → **261,0 KB**.

### Segunda passada — pacote de arte v3 e regras

- A tela de aprimoramentos deixou o atlas de 12 recortes de 68px e passou a
  mostrar uma cena por aprimoramento (`static/img/melhorias/<setor>.webp`), mais
  três para as ampliações de infraestrutura (`static/img/infraestrutura/`). São
  15 WebP de 560×315, ~37 KB cada, todas com `loading="lazy"` e dentro de uma
  etapa fechada do stepper — não entram no carregamento inicial de `/decisoes/`.
- O `orion-melhorias-atlas.webp` foi removido, junto com as coordenadas de atlas
  que o serviço calculava.

### Terceira passada — telas que a revisão de regras criou

- **`/financiamento/`, nova.** Três seções: posição (dívida, próxima cobrança,
  juros pagos), parcelamento e contratos. A tabela de parcelamento põe rodadas,
  taxa por rodada, primeira parcela e total de juros lado a lado — o trade-off
  inteiro em uma tela, **sem nenhum conselho**: a equipe decide com os números à
  vista, e a tela não antecipa a consequência da escolha. Entrada no menu depois
  de "Decisões por rodada". Renderização conferida com 15 opções de
  parcelamento, e coberta em `test_financiamento.TelaDeFinanciamentoTest`.
- **`/ajuda/` ganhou "Caixa negativo e financiamento"**, com entrada no índice
  lateral, e a resposta do FAQ sobre rodada sem submissão foi corrigida: as
  decisões da última rodada válida são repetidas, os investimentos não.
- **Cartões de aprimoramento com escopo de praça.** O centro de armazenagem
  regional usa um `<select name="praca">` com rótulo, no mesmo padrão do seletor
  de linha. Projeto fora do catálogo atual que a equipe tenha comprado continua
  no lugar, com a nota "a equipe mantém o que contratou" e sem formulário.

**Ainda aberto:** P1-6 (primeira dobra no celular), P2-1 a P2-4, P2-6, P2-7, P2-9
(dois critérios de autoridade) e os P3 — inclusive a ausência de favicon. Nenhum
deles bloqueia a publicação.

---

## Placar

| # | Dimensão | Nota | Achado principal |
|---|----------|------|------------------|
| 1 | Acessibilidade | 3/4 | Base sólida; faltam páginas de erro próprias e 2 saltos de heading |
| 2 | Performance | 1/4 | 11,7 MB de PNG; o logo do cabeçalho sozinho tem 1,07 MB |
| 3 | Tematização | 3/4 | 528 usos de token, tema claro e escuro funcionam; 64 hex soltos |
| 4 | Responsivo | 3/4 | Sem overflow em nenhuma largura; 1ª dobra mobile é só cromo |
| 5 | Integridade de implementação | 3/4 | Sistema próprio e coerente; um defeito sistêmico de `[hidden]` |
| **Total** | | **13/20** | **Aceitável — trabalho significativo antes de publicar** |

## Veredito de integridade de implementação: **passa**

O ORION não é um template genérico. Existe um design system próprio (`o-*`, 528
referências a custom properties), componentes que só fazem sentido neste produto
(planta da fábrica, boletim de evento, trilho com contagem regressiva, stepper de
decisões) e comentários no código citando as seções da especificação (§11.2, 2.1,
10.4) com a justificativa da escolha. O painel do aluno e o do professor compartilham
tipografia, paleta, grade e navegação — a integração do PR #73 não deixou dois
produtos diferentes. É trabalho intencional.

O que derruba a nota não é a concepção, é a entrega: peso de assets e um defeito de
CSS que vaza um aviso falso para a tela principal do aluno.

---

# P0 — Bloqueiam a publicação

### [P0-1] Aviso "Sem conexão" aparece permanentemente, com a rede funcionando
- **Local**: `static/css/styles.css:824-826` (`.o-note { display: block }`) · `simulador_operacional/app/templates/painel_grupo.html:18`
- **Categoria**: Integridade de implementação
- **Evidência**: em `/painel/` e `/decisoes/`, com `navigator.onLine === true`, o
  elemento tem o atributo `hidden` presente e `getComputedStyle().display === "block"`.
  Reproduzido criando um `.o-note` novo com `hidden = true`: também renderiza.
- **Causa**: `.o-note { display: block }` é uma regra de autor e vence o
  `[hidden] { display: none }` da folha do navegador. O `hidden` do template e o
  `aviso.hidden = !offline` de `rascunho.js:93` deixam de ter efeito.
- **Impacto**: todo aluno, em toda rodada, vê "Sem conexão. O envio precisa de rede."
  logo acima do H1 da tela onde ele vai submeter as decisões. Ensina a ignorar o
  aviso — e quando a queda for real, ele não vai significar nada.
- **Correção**: uma linha, no topo de `styles.css`: `[hidden] { display: none !important; }`.
  O remendo pontual em `areas_jogo.css:216` (`.o-melhoria-arte--planta[hidden]`)
  mostra que o problema já foi encontrado antes e tratado caso a caso.
- **Comando sugerido**: `/impeccable harden`

### [P0-2] 11,7 MB de PNG; o logo do cabeçalho tem 1,07 MB
- **Local**: `static/img/`
- **Categoria**: Performance
- **Evidência**:

  | Arquivo | Peso | Dimensão | Onde carrega |
  |---|---|---|---|
  | `orion-fabrica.png` | 2,32 MB | 1672×941 | **não é usado por nada** |
  | `orion-fabrica-setorial.png` | 2,04 MB | 1672×941 | painel e 24 miniaturas em /decisoes/ |
  | `orion-melhorias-atlas.png` | 1,72 MB | 1086×1448 | sprites das melhorias |
  | `orion-brand-hero.png` | 1,65 MB | 1672×941 | home |
  | `orion-logo-portrait.png` | 1,30 MB | 1122×1402 | **não é usado por nada** |
  | `orion-emblem.png` | 1,29 MB | 1254×1254 | precarregado pelo service worker |
  | `orion-logo-horizontal.png` | 1,07 MB | 2172×724 | **cabeçalho de toda página** |

- **Impacto**: a home custa 2,7 MB antes de qualquer interação; o painel do aluno com
  o módulo de infraestrutura ligado passa de 6 MB. Contra o RNF-01 (resposta < 2 s) e
  o RNF-02 (100 usuários simultâneos): uma turma de 100 alunos abrindo o painel move
  cerca de 600 MB da banda do VPS de uma vez.
- **Correção**: reencodar em WebP/AVIF mantendo as dimensões (a planta precisa dos
  1672px: ela renderiza a 700px em tela de 2× DPI). Esperado: 200–350 KB por imagem,
  ~90% de redução. O logo do cabeçalho deve ser um SVG ou um PNG de ~400px de largura.
  Apagar `orion-fabrica.png` e `orion-logo-portrait.png` (3,6 MB mortos) ou dar-lhes
  uso — ver a seção da fábrica adiante. Tirar o emblema de 1,29 MB do precache do
  service worker (`sw.js`, lista `CASCA`).
- **Comando sugerido**: `/impeccable optimize`

### [P0-3] Em produção a aplicação sobe sem CSS
- **Local**: `simulador_operacional/simulador_operacional/settings.py:108-109`
- **Categoria**: Performance / publicação
- **Evidência**: existe `STATIC_URL` e `STATICFILES_DIRS`, mas **não existe
  `STATIC_ROOT`**, não há WhiteNoise no `MIDDLEWARE` e não há configuração de nginx
  no repositório. `urls.py:11` só serve estáticos quando `DEBUG` é verdadeiro.
- **Impacto**: com `DJANGO_DEBUG=False`, `collectstatic` nem roda, e nenhum CSS, JS
  ou imagem é servido. A aplicação abre como HTML cru.
- **Correção**: definir `STATIC_ROOT`, e então WhiteNoise (mais simples) ou um
  `location /static/` no nginx do VPS. Decidir junto com a divisão do VPS.

### [P0-4] `SECURE_SSL_REDIRECT` atrás de proxy vira laço de redirecionamento
- **Local**: `settings.py:113`
- **Categoria**: Publicação
- **Evidência**: `SECURE_SSL_REDIRECT = not DEBUG` está ativo, mas não há
  `SECURE_PROXY_SSL_HEADER` nem `CSRF_TRUSTED_ORIGINS`.
- **Impacto**: com nginx terminando o TLS, o Django vê `http` em toda requisição e
  redireciona para `https` indefinidamente — a aplicação não abre. Sem
  `CSRF_TRUSTED_ORIGINS` contendo `https://orionsimulador.com.br`, todo POST (login,
  submissão de decisões) é recusado com 403.
- **Correção**: `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` e
  `CSRF_TRUSTED_ORIGINS = ["https://orionsimulador.com.br", "https://www.orionsimulador.com.br"]`,
  com o `proxy_set_header X-Forwarded-Proto $scheme` correspondente no nginx.

---

# P1 — Corrigir antes de abrir para a turma

### [P1-1] O "antes e depois na planta" é ilegível
- **Local**: `partials/melhorias_fabrica.html:14-26` · `static/css/areas_jogo.css`
- **Categoria**: Responsivo / layout
- **Evidência medida em tela a 1440px**: o cartão da melhoria tem 351px e é dividido
  em duas figuras de 121px. A planta renderiza a **119×67px** (7,1% da imagem) e a
  peça instalada, que é o objeto da comparação, renderiza a **9×9px**.
- **Impacto**: baixa-se 2,04 MB para mostrar uma diferença de nove pixels. "Antes" e
  "Depois" são, a olho nu, a mesma imagem. A lógica está certa (verifiquei: ao
  escolher a linha B a peça vai para `--x:31% --y:42.8%`, a legenda muda para
  "Linha B"); o que não funciona é o tamanho em que isso é mostrado.
- **Correção**: tirar a comparação de dentro da coluna do cartão. Um diálogo ao clicar,
  com as duas plantas a ≥480px cada, ou uma planta só com alternância antes/depois.
- **Comando sugerido**: `/impeccable layout`

### [P1-2] O módulo de melhorias vem desligado na turma de demonstração
- **Local**: `seed_turma_demo` → `GameConfig.infraestrutura = False` (também `pessoas`
  e `eventos_estendidos`)
- **Impacto**: quem monta uma demonstração — inclusive o professor avaliando o
  sistema — nunca vê a parte mais nova e mais elaborada do produto. Só descobri o
  módulo lendo o código. Vale ligar os três no jogo simulado do deploy.

### [P1-3] Página 403/404/500 é a do Django, em inglês
- **Local**: não existem `403.html`, `404.html`, `500.html`
- **Evidência**: `GET /register/` devolve `<html lang="en"><title>403 Forbidden</title>`
  sem CSS. A rota é só para gamemaster (`views.py:504-511`), o que está correto, mas
  o README ainda manda o usuário acessar `/register/` para criar conta.
- **Correção**: três templates estendendo `base.html` e corrigir o README.

### [P1-4] Salto de heading h1 → h3
- **Local**: `/relatorios/` e `/relatorios/comparativos/` ("Relatórios financeiros" h1
  seguido de "Consolidado por rodada e grupo" h3)
- **WCAG**: 1.3.1 Info and Relationships (A)

### [P1-5] Gráfico vazio com eixo fracionário
- **Local**: `/gerenciamento/`, "Submissões por rodada"
- **Evidência**: com zero submissões o gráfico ocupa a altura cheia com eixo
  0 / 0,1 / 0,2 … 1 para uma contagem de equipes, que é inteira.
- **Correção**: estado vazio com uma frase, e `stepSize: 1` no eixo.

### [P1-6] A primeira dobra no celular é toda cromo
- **Evidência** (375×812, `/decisoes/`): logo, botão Menu, seletor de tema, Sair,
  trilho com contagem, selo de submissão, dois boletins de evento e o aviso falso de
  conexão — o H1 "Decisões por rodada" aparece só depois disso. Sem o P0-1 já melhora;
  ainda assim os boletins deveriam ser recolhíveis no celular.

### [P1-7] Service worker precarrega 1,29 MB
- **Local**: `templates/sw.js`, lista `CASCA`
- **Impacto**: o custo é pago na primeira visita de todo aluno, para uma imagem que
  só aparece como marca d'água.

---

# P2 — Próxima passada

| # | Achado | Local |
|---|--------|-------|
| P2-1 | Faixa lateral de 3px em caixa arredondada, repetida em 48 ocorrências a partir de 4 regras | `styles.css:264, 364, 829, 1648` |
| P2-2 | Cartão dentro de cartão (fieldset dentro de painel) | `/avaliacao/`, `/painel/`, `/decisoes/`, `/grupos/` |
| P2-3 | Conteúdo encostado na borda do trilho e do envoltório de tabela | `.o-rail`, `.o-tablewrap` |
| P2-4 | Hierarquia tipográfica plana: h3 16px, body 16px, h4 15px (passo 1,07:1) | `/decisoes/` |
| P2-5 | Texto funcional a 9px ("R$" no cabeçalho do ranking): `0.75em` sobre `0.75rem` | `styles.css:616` |
| P2-6 | Linha de texto com ~132 caracteres | `/ranking/` |
| P2-7 | Ritmo de heading invertido no celular (h3 com 12px acima e 12px abaixo) | `/ajuda/` |
| P2-8 | Botões "Contratar" desalinhados: cartões de melhoria com alturas diferentes na mesma linha | `melhorias_fabrica.html` |
| P2-9 | Dois critérios de autoridade: o menu usa `user.is_staff`, o cadastro usa `tipo_usuario == 'gamemaster'` | `base.html:60` vs `views.py:511` |

# P3

- Saturação de travessão: 42 em `/decisoes/`, 19 em `/ajuda/`.
- Última linha de parágrafo com uma palavra só, em 7 blocos.
- A arte da fábrica é noturna e não tem variante para o tema claro: no tema claro o
  painel tem um bloco escuro de 700×394 no meio.
- O atlas de sprites assume exatamente 12 melhorias numa grade 3×4
  (`(i % 3) * 50`, `(i // 3) * 100 / 3`, em `melhorias_fabrica.py:106`). Está correto
  hoje — o PNG é 1086×1448, ou seja 3×4 peças de 362px — mas a 13ª melhoria quebra a
  grade em silêncio.

---

# Módulo de aprimoramentos — auditoria de lógica

Conferi `services/melhorias_fabrica.py`, `modelos_operacao.py`, os parciais e
`static/js/planta_fabrica.js`, com o módulo ligado e as 12 melhorias na tela.

**O que está correto:**

- **Ativação na rodada seguinte** é consistente entre as duas pontas.
  `ProjetoSetorialGrupo.rodada_ativacao` é sempre `rodada_aquisicao + 1`; a interface
  testa `rodada_ativacao <= rodada` e o motor filtra `rodada_aquisicao__lt=rodada`.
  São a mesma condição escrita de dois jeitos — concordam hoje, mas é uma regra
  duplicada em dois arquivos (risco de manutenção, não defeito).
- **Módulos extras** (`pessoas`, `eventos_estendidos`) são respeitados nos dois lados:
  `contexto_melhorias` marca `habilitado` e `projetos_novos_ativos` exclui do cálculo
  o projeto cujo módulo está desligado. Um projeto contratado antes de o professor
  desligar o módulo deixa de surtir efeito e o cartão explica por quê.
- **Posicionamento por linha**: `LINHAS_Y = {A: 30,6; B: 42,8; C: 54,7}` casa com as
  três baias da arte. Testei: escolher a linha B move a peça para `y: 42,8%` e a
  legenda vira "Linha B". Sem linha escolhida, `local` é `None`, a peça fica oculta e
  a legenda diz "Selecione a linha".
- **Restrição de unicidade** `uniq_projeto_setor_grupo` impede contratar a mesma
  melhoria duas vezes.
- As 24 plantas de `/decisoes/` estão dentro de `<details>` fechados e com
  `loading="lazy"` — não são baixadas até o aluno abrir a comparação. Isso é cuidado
  real, e é o que impede o P0-2 de ser pior do que já é.

**Defeitos encontrados:**

1. **O "Antes" não mostra a sua fábrica** (P1-1 acima tem o problema de tamanho; este
   é de conteúdo). As duas figuras incluem `planta_fabrica.html` sem `principal`, então
   nenhuma das duas desenha as melhorias já instaladas nem as ampliações de
   infraestrutura. A equipe que já tem três peças na planta vê "Antes: fábrica vazia"
   e "Depois: fábrica vazia + esta peça". A comparação deveria ser entre o estado atual
   e o estado atual mais a peça — basta passar `principal=True melhorias=... infraestrutura=...`
   nos dois includes de `melhorias_fabrica.html:17` e `:21`.
2. **A peça só aparece na planta principal se `item.ativo`** (`planta_fabrica.html:21`).
   Uma melhoria contratada nesta rodada, que só ativa na próxima, some da planta até
   lá — e o aluno acabou de pagar por ela. O cartão informa a data de ativação, mas a
   planta, que é o painel de estado, não registra o compromisso. Vale desenhar a peça
   contratada-e-não-ativa com tratamento distinto (contorno, meia opacidade).
3. **As miniaturas do atlas** renderizam a 68×68 a partir de peças de 362×362. A
   redução é aceitável, mas as 12 peças ficam parecidas demais nesse tamanho para
   funcionarem como identificação visual do cartão.

---

# A questão da fábrica anterior

`orion-fabrica.png` (2,32 MB) não é referenciada em lugar nenhum do código — a busca
anterior casava por prefixo com `orion-fabrica-setorial`. Está órfã no repositório.

**Recomendação: manter a planta setorial nova. A anterior não serve para esta tela**,
e não é questão de gosto:

1. **A nova é um tabuleiro; a anterior é um quadro.** O código depende de três faixas
   horizontais fixas (`LINHAS_Y = {A: 30,6; B: 42,8; C: 54,7}`) e de coordenadas planas
   em porcentagem. A arte nova tem exatamente três baias paralelas demarcadas em
   amarelo. A anterior tem máquinas em diagonal, sem posições repetíveis.
2. **A nova tem vazio de propósito.** Seis vagas de palete livres no armazém, seis
   boxes de doca vazios, área de equipe só com uma mesa. São os pontos de pouso das
   12 melhorias. A anterior já está cheia: uma estante ou doca nova não teria onde
   cair e leria como sujeira.
3. **A projeção permite sprites planos.** A nova é quase ortográfica, então
   `--x/--y/--largura` em porcentagem assentam. A perspectiva oblíqua da anterior
   exigiria escala e cisalhamento por posição; peça vinda de um atlas plano não
   assentaria em canto nenhum.
4. **A progressão é o ponto pedagógico.** Começar quase vazio e ir enchendo conforme a
   equipe investe é o que a tela precisa contar. Começar cheio elimina a recompensa.

Verifiquei o tamanho em uso: no painel a planta nova renderiza a 700×394 com os
rótulos de zona e as letras A/B/C legíveis. Funciona.

**O que fazer com a anterior:** ela é a melhor imagem de "fábrica madura, em plena
operação" que existe no projeto, e a densidade que atrapalha no tabuleiro é uma
qualidade como ilustração. Dois destinos naturais, se você quiser aproveitá-la:
a tela de **classificação final** (`/classificacao/`), como fecho da simulação, ou a
página **offline**. Fora isso, apagar — são 2,32 MB parados. Não fiz a mudança porque
a condição que você colocou ("caso fique melhor") não se verificou; diga qual destino
prefere e eu aplico.

**Assets que ajudariam**, já que você ofereceu: o logo do cabeçalho em **SVG**
(resolve sozinho boa parte do P0-2, porque ele carrega em toda página) e, se existir,
a planta setorial **sem as luzes noturnas** para o tema claro (P3).

---

# Padrões sistêmicos

- **Peso de imagem é o problema dominante.** Sete PNGs acima de 1 MB, dois deles sem
  uso. Nenhuma conversão para formato moderno. Uma única passada de reencodagem
  resolve mais do que todos os outros itens de performance somados.
- **O `[hidden]` derrotado por classe** não é um caso isolado: já havia sido remendado
  pontualmente em `areas_jogo.css:216`. Corrigir na raiz evita a terceira ocorrência.
- **A faixa lateral de 3px** virou o recurso padrão para marcar estado (aviso, item de
  menu ativo, cartão de decisão). 48 ocorrências a partir de 4 regras.

# O que está bom e deve ser preservado

- Acessibilidade de base feita a sério: link "Pular para o conteúdo", `lang="pt-BR"`,
  `aria-label` na navegação, `aria-current` na página atual, `aria-expanded` nos menus,
  rótulo oculto no seletor de tema, `role="status"` nas mensagens e região viva para a
  contagem regressiva. **Todas as imagens têm texto alternativo** — e os alternativos
  da planta mudam conforme o contexto (principal, prévia, antes).
- Nenhuma falha de contraste em 12 telas a duas larguras. Nenhum overflow horizontal a
  375px. Nenhum alvo de toque abaixo do mínimo.
- Tema claro e escuro definidos antes da pintura, sem piscar, com `color-scheme`.
- Fontes servidas pela própria aplicação, com a razão escrita no template: sala sem
  internet renderizava tudo na fonte de reserva.
- `prefers-reduced-motion` tratado em dois blocos.
- O service worker recusa enfileirar POST de propósito, e o comentário explica: fila
  entregaria decisão fora do prazo e furaria o §11.1.
- Os cartões de projeto setorial avisam quando a economia estimada não paga o
  investimento no prazo do jogo. Isso é ensino, não enfeite.

# Ações recomendadas, em ordem

1. **[P0]** `/impeccable harden` — `[hidden]`, páginas de erro 403/404/500.
2. **[P0]** `/impeccable optimize` — reencodar os 7 PNGs, apagar os 2 órfãos, tirar o
   emblema do precache, trocar o logo do cabeçalho por SVG.
3. **[P0]** Publicação: `STATIC_ROOT`, WhiteNoise ou nginx, `SECURE_PROXY_SSL_HEADER`,
   `CSRF_TRUSTED_ORIGINS`.
4. **[P1]** `/impeccable layout` — comparação antes/depois em tamanho utilizável;
   alinhar os botões dos cartões de melhoria.
5. **[P1]** Passar o estado atual da fábrica para os dois lados da comparação e
   desenhar a peça contratada e ainda não ativa.
6. **[P1]** Estado vazio do gráfico de submissões; eixo inteiro.
7. **[P2]** `/impeccable typeset` — hierarquia em `/decisoes/`, 9px do ranking,
   medida de linha do ranking.
8. **[P2]** `/impeccable quieter` — reduzir a faixa lateral de 3px a um uso só.
9. **[P2]** `/impeccable polish` — passada final.
