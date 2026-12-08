# Smoke Test Checklist

## Objetivo
Validar rapidamente os fluxos críticos após mudanças ou antes de release.

## Automacao (tecnica)
Rodar fluxo tecnico automatizado com relatorio:
`python tools/run_smoke.py`

Saida:
- status no terminal (pass/fail por etapa);
- relatorio em `docs/reports/smoke_YYYYMMDD_HHMMSS.md`.

## Pré-requisitos
- Banco migrado: `python manage.py migrate`
- Dados base: `python manage.py seed_dados_base`
- Usuário gamemaster existente.
- Pelo menos um grupo com membros.

## Roteiro Gamemaster
1. Login com perfil gamemaster.
2. Acessar `/config/wizard/`:
- preencher etapas 1 e 2;
- confirmar na etapa 3;
- validar mensagem de sucesso.
3. Abrir rodada em `/abrir_rodada/`.
4. Definir/validar CEO da rodada (via admin/API `ceos-rodada`).
5. Executar fechamento:
- `python manage.py fechar_rodadas`
6. Validar:
- `/relatorios/` com consolidado preenchido;
- `/ranking/` com score multicritério;
- `/jobs/` com execução registrada e `correlation_id`.

## Roteiro Grupo (CEO da rodada)
1. Login como usuário do grupo.
2. Acessar `/painel/`.
3. Registrar compra de MP.
4. Registrar produção.
5. Registrar distribuição.
6. Registrar investimento:
- marketing (cidade);
- máquinas/RH (produto);
- financeiro (aplicar/resgatar).
7. Contratar um aprimoramento que pede escopo: um de linha (dosagem
   inteligente) e o de praça (centro de armazenagem regional). Sem escopo
   escolhido a compra tem de ser recusada.
8. Enviar submissão oficial.
9. Validar bloqueio de edição após submissão.
10. Acessar `/financiamento/`. Sem dívida, a tela abre vazia sem erro.
11. Acessar `/ajuda/` e conferir a seção "Caixa negativo e financiamento".

## Validações de Resultado
1. Em rodada seguinte, validar ativação D+1 de máquinas/RH.
1b. Deixar um grupo sem decisão e fechar a rodada: conferir a multa de 10% no
   campo de penalidades do relatório, as decisões repetidas da rodada anterior
   e, se o caixa tiver fechado negativo, o empréstimo em `/financiamento/` com
   o caixa em zero. O DRE da rodada tem de continuar fechando — a parcela do
   financiamento tem linha própria.
2. Confirmar saldo aplicado com rendimento financeiro.
3. Confirmar demanda por cidade+produto respeitando teto.
4. Confirmar evento de estado (quando ocorrer) impactando o fluxo.
5. Exportar PDF/Excel em `/relatorios/`.

## Critério de Aprovação
- Nenhum erro 500 em fluxos acima.
- Dados persistidos em relatórios/ranking/jobs.
- Regras de negócio chave observadas (CEO da rodada, D+1, demanda por produto, isolamento por jogo).

## Observacao
A automacao cobre sanidade tecnica e testes de fluxo.
A validacao de usabilidade percebida (clareza, fluidez, entendimento) continua sendo manual.

## Registro de Sessao Manual
Use `docs/USABILITY_SESSION_TEMPLATE.md` para registrar evidencias, friccoes e decisoes da sessao.
