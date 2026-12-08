# Documentacao ORION

Este diretorio concentra toda a documentacao funcional, tecnica e operacional do projeto.

## Fonte canonica por assunto
- Escopo e andamento de implementacao: `GUIA_IMPLEMENTACAO.md` (fonte de verdade; `BACKLOG.md` e historico)
- Historico de mudancas por versao: `CHANGELOG.md`
- Versao corrente de release: `VERSION`
- Procedimentos operacionais: `RUNBOOK_OPERACAO.md`
- Validacao rapida pos-deploy: `SMOKE_TEST_CHECKLIST.md`
- Regras que divergem ou faltam na especificacao, para levar ao autor: `RATIFICACOES_PENDENTES.md`
- Decisoes nao informadas (§11.2), teto de rodadas e financiamento: `REGRAS_11-2_E_RODADAS.md`
- Catalogo v2 dos aprimoramentos e preservacao do historico: `MIGRACAO_APRIMORAMENTOS_V2.md`
- Publicacao na VPS, ao lado do ARPI-IMOB: `../deploy/vps/PROVISIONAMENTO.md`
- Registro de sessao de usabilidade: `USABILITY_SESSION_TEMPLATE.md`
- Processo de release: `RELEASE_CHECKLIST.md`
- Backup e restauracao: `BACKUP_RESTORE_CHECKLIST.md`
- Artefatos de release (resumo, plano e historico): `release/`

## Regra de documentacao
- Evitar duplicacao de conteudo entre arquivos.
- Quando necessario, registrar apenas resumo curto e referenciar o documento canonico.

## Estrutura
- [Proposta de evolução e protótipo](prototipo-evolucao/ORION-proposta-de-evolucao.md).
  Para testar o protótipo, baixe ou clone o repositório e abra
  `docs/prototipo-evolucao/ORION-prototipo.html` no navegador. É uma demonstração
  com dados fictícios. As instruções de configuração dos módulos no sistema
  estão em [Pesquisa, pessoas e infraestrutura](PILOTO_MODULOS.md).
- `roadmap.md`: ideias e sugestoes de evolucao.
- `release/`: notas e artefatos de releases (`rc1`, `rc2`, etc.).
- `reports/`: relatorios gerados por automacao (smoke).
- `USABILITY_SESSION_TEMPLATE.md`: template para sessao manual de usabilidade.
