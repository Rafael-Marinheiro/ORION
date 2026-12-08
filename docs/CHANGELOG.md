# Changelog

## Não publicado — 2026-12-07

**Seis regras novas, nenhuma do Dr. Pio.** Estão em
`docs/RATIFICACOES_PENDENTES.md`, itens 8 a 13, com a pergunta de cada uma e
o custo de reverter.

- **Decisões não informadas (§11.2) completas.** A equipe que não decide tem a
  decisão da última rodada válida repetida — produção, distribuição e compra
  de insumos —, além da multa de 10%, que passou a ser gravada no campo
  `penalidades`. Até aqui os dois relatórios que leem esse campo mostravam
  zero.
- **Empréstimo compulsório.** Quem fecha a rodada com caixa negativo toma um
  empréstimo do tamanho do rombo, a 3,5% por rodada em uma parcela e +0,1 p.p.
  por rodada de parcelamento, até 5,0%. Tela própria em `/financiamento/`,
  onde a equipe pode reparcelar enquanto nenhuma parcela foi cobrada. A
  parcela tem linha própria no DRE.
- **O RN-09 continua valendo.** A rodada socorrida por empréstimo conta como
  rodada de caixa negativo para a restrição de investimento.
- **Rodadas até 15.** O professor escolhe de 3 a 15; o RN-02 escreve 12, que
  continua disponível.
- **Catálogo v2 dos aprimoramentos.** Três projetos substituídos e um
  reformulado: sistema de dosagem inteligente (−5% de insumo na linha), centro
  de armazenagem regional (taxa de 2% para 1,5% na praça), programa de
  valorização profissional (+2 pontos com produção efetiva e carga de 65% a
  80%) e centro de capacitação técnica (treinamento de R$ 12.000 para
  R$ 9.000).
- **Nada de histórico foi reescrito.** Os quatro projetos aposentados saíram da
  oferta e continuam valendo, medindo e aparecendo para quem os comprou.
  Nenhum código foi renomeado ou reaproveitado.
- **A planta da fábrica voltou a ser só a planta.** Os aprimoramentos têm tela
  própria, com uma cena por cartão; nenhuma peça é desenhada sobre a planta.

## Piloto de pesquisa, pessoas e infraestrutura

- Professor habilita os módulos por turma antes da primeira rodada.
- Decisões incluem pesquisa comprada por praça, treinamento e um projeto de armazenagem.
- O acompanhamento docente e os relatórios conciliam pesquisas, satisfação e armazenagem com o fechamento.
- A fábrica leva às etapas de decisão e o catálogo abre no contexto de Compra e Produção.

## Evolução do fluxo da turma

- As equipes podem consultar decisões de rodadas anteriores em modo de leitura.
- Distribuição ganhou mapa de praças, teto público do produto e estimativa de frete pelo lote. A praça selecionada tem sublinhado e os marcadores têm foco visível pelo teclado.
- O catálogo opcional ganhou dois eventos regionais favoráveis e dois adversos, com efeitos de demanda ou frete.
- A proposta de pesquisa paga, satisfação e infraestrutura agora tem protótipo navegável no repositório.

## Não publicado — 2026-09-20

- Base regional conferida com IBGE e fontes rodoviárias; demanda recalculada.
- Cadastro sem usuários órfãos, e-mails repetidos ou múltiplos líderes.
- Escrita administrativa restrita ao professor; limites e pesos usam o jogo.
- Cinco pesos documentados na configuração; remoção do administrador com senha fixa.
- Ensaio de primeira turma com três rodadas e roteiro operacional local.
- Sorteio agendado respeita o jogo da rodada, sem misturar turmas de mesmo número.
- Falha durante o fechamento desfaz os efeitos da rodada, permitindo nova
  tentativa sem duplicar débitos ou rendimentos; o diagnóstico da falha é preservado.


## [1.0.0-rc2] - 2026-03-09

### Added
- Trilha de migracao limpa para CI em `app/migrations_ci`.
- `settings_ci` para validacao de ambiente limpo.
- Checklist dedicado de backup/restore em `docs/BACKUP_RESTORE_CHECKLIST.md`.
- Cobertura critica dedicada em `.coveragerc-critical`.
- Novos testes de servicos basicos (`producao`, `vendas`, `investimentos`).

### Changed
- Pipeline CI atualizado com validacoes de build, migracao e seed em ambiente limpo.
- Gate de cobertura ajustado para regras criticas (meta >=85%).
- Runbook e release checklist atualizados para fluxo operacional atual.

### Fixed
- Erros de runtime em `views.py` (import `csv`) e permissao de cadastro (apenas gamemaster).
- Coerencia do modelo `Investimento` com servicos e testes.
- Servicos legados (`distribuicao`, `classificacao`, `fechamento`) alinhados ao schema atual.
- Suite de testes estabilizada para 70 cenarios passando.

## [1.0.0-rc1] - 2026-03-09

### Added
- Capacidade dedicada por produto (A/B/C) com operadores por linha.
- Consolidado persistido por grupo/rodada.
- CEO por rodada e auditoria de submissoes.
- Demanda por cidade+produto com teto por produto.
- Investimentos por cidade/linha e aplicacao financeira com rendimento.
- Eventos de estado (atraso MP, retencao, bloqueio de producao, quebra de estoque).
- Dashboard de jobs e registro de execucao com `correlation_id`.
- Wizard de configuracao em 3 etapas.
- Novos endpoints API para consolidados, CEOs, auditoria, demanda, aplicacoes e jobs.
- Pipeline CI com gate de cobertura.
- Documentacao operacional (smoke test, runbook e release checklist).
