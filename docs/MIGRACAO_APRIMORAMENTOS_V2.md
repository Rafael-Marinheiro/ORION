# Migração do catálogo de aprimoramentos para a v2

> **IMPLEMENTADO em 07/12/2026.** Este documento era o roteiro; ficou como
> registro do que foi decidido e por quê. O caminho escolhido foi o **(b)** da
> seção de histórico: os códigos antigos permanecem no enum como legado e os
> novos foram acrescentados, separando o que está **à venda** (`MELHORIAS`) do
> que o jogo **sabe ler** (`CONHECIDOS = MELHORIAS + LEGADO`). Nenhuma linha
> de banco foi reescrita e nenhuma migração de dados foi necessária.
>
> O que entrou:
>
> | Mudança | Onde |
> |---|---|
> | `setor` de 16 para 32 caracteres | `migrations/0029_aprimoramentos_v2.py` |
> | `praca` (FK para `Cidade`), escopo do centro regional | idem |
> | `ajuste_valorizacao` na satisfação da rodada | idem |
> | `LEGADO` e `CONHECIDOS` | `app/services/melhorias_fabrica.py` |
> | Dosagem: `fator_dosagem` no teto **e** no consumo | `app/services/estoque.py` |
> | Centro regional: `taxa_armazenagem_da_praca` | `app/services/operacao_piloto.py` |
> | Valorização: faixa de carga em `_variacao_satisfacao` | idem |
> | Capacitação: `custo_treinamento(grupo, rodada)` | idem |
> | Seletor de praça no cartão | `templates/partials/melhorias_fabrica.html` |
> | Cobertura das quatro regras | `app/tests/test_aprimoramentos_v2.py` |
>
> As quatro regras **continuam pendentes de ratificação** do Dr. Pio — itens
> 10 a 13 de `RATIFICACOES_PENDENTES.md`. Implementado não é ratificado.

Para quem for implementar isso no backend.

A revisão estratégica do catálogo de aprimoramentos mexeu em quatro projetos. Três deles
**substituem** o projeto atual — coisa diferente, com outra regra, outro preço e outra arte — e
um é **reformulação** do mesmo projeto. A diferença importa mais do que parece: na substituição
o registro histórico fala de um projeto que deixou de existir, e na reformulação ele continua
falando do mesmo projeto com números novos.

A fonte desta migração é `docs/prototipo-evolucao/aprimoramentos/data/catalogo.json`
(espelhado em `catalog-data.js`). Nada aqui inventa regra que o catálogo não traga; onde o
catálogo cala, este documento diz que é pendência, não suposição.

O protótipo em `docs/prototipo-evolucao/aprimoramentos/` já mostra os 15 cartões (11 regras
atuais e 4 propostas marcadas "Proposta v2"), e as confirmações dos quatro propostos dizem na
tela que não debitam, não ativam e não executam regra. Ele é referência visual e de texto, não
de implementação.

## 1. O mapa de substituição

| Antigo (código gravado) | Novo | Tipo | Preço | Efeito segundo o catálogo |
|---|---|---|---|---|
| `celula` — Célula de produção adicional | `dosagem_inteligente` — Sistema de dosagem inteligente | **substituição** | R$ 16.000 | −5% de consumo de insumos da linha selecionada |
| `estantes` — Porta-paletes de alta densidade | `armazenagem_regional` — Centro de armazenagem regional | **substituição** | R$ 8.500 | taxa de armazenagem da praça de 2% para 1,5% (−25%) sobre estoque elegível de A e C numa praça selecionada |
| `reserva` — Reserva de operadores polivalentes | `valorizacao` — Programa de valorização profissional | **substituição** | R$ 7.000 | +2 pontos de satisfação quando há produção efetiva e carga entre 65% e 80% |
| `centro_treino` — Centro de treinamento | `capacitacao_tecnica` — Centro de capacitação técnica | **reformulação** | R$ 7.000 (inalterado) | treinamento avulso cai de R$ 12.000 para R$ 9.000 e o projeto mantém os +5 pontos do treinamento, em vez de elevá-los a +7 |

As três primeiras linhas não são renomeações. A célula adiciona máquinas e minutos nominais e
exige operadores; a dosagem mexe no consumo de matéria-prima. O porta-paletes amplia espaço
interno da fábrica; o centro regional desconta taxa na praça, que é outro lugar do balanço. A
reserva realoca operadores entre linhas; a valorização é um bônus de satisfação. Um aluno que
comprou a célula não comprou dosagem, e nenhum relatório pode passar a dizer que comprou.

O quarto caso é diferente: o centro de treinamento continua sendo o centro de treinamento. Muda
o número que ele produz. É por isso que, em `simulador_operacional/app/services/melhorias_fabrica.py:66-70`,
ele é o único dos quatro que conservou a arte no `COM_ARTE` — os outros três ficaram sem cena
justamente porque as imagens novas retratam os substitutos.

## 2. O que muda em cada arquivo do backend

### `simulador_operacional/app/modelos_operacao.py`

A enum `ProjetoSetorialGrupo.Setor` está nas linhas 37-51. Os quatro códigos envolvidos são
`CELULA = "celula"` (41), `ESTANTES = "estantes"` (43), `TREINAMENTO = "centro_treino"` (49) e
`RESERVA = "reserva"` (51). Os três novos códigos entram aqui; o quarto (`centro_treino`) não
precisa mudar de valor, porque a reformulação não troca o projeto. Ver a seção 3 antes de
escrever uma linha aqui.

Um detalhe que trava a migração logo no primeiro `makemigrations`: o campo é
`setor = models.CharField(max_length=16, ...)` na linha 54. `dosagem_inteligente` tem 19
caracteres, `capacitacao_tecnica` 19 e `armazenagem_regional` 20. Sem aumentar o `max_length`
(32 cobre com folga), os códigos novos não cabem — e em SQLite a validação nem sempre estoura
na gravação, então o erro aparece tarde. A migração do campo é obrigatória e independe de
qualquer decisão sobre histórico.

A `UniqueConstraint(fields=["grupo", "setor"], name="uniq_projeto_setor_grupo")` na linha 70
significa que um grupo tem no máximo um registro por código. Se um dia alguém converter
registros antigos para os códigos novos, a conversão não colide — o que é pior, porque ela
passa silenciosa.

### `simulador_operacional/app/services/melhorias_fabrica.py`

O dicionário `MELHORIAS` (linhas 35-48) é a espinha do módulo: `contexto_melhorias` (100)
monta a tela iterando sobre ele, `projetos_novos_ativos` (73) filtra o que vale por rodada com
`setor__in=MELHORIAS`, e `medicao_publicada` (93) só publica medições cujo código ainda esteja
em `MELHORIAS`. Três consequências que valem mais que o diff:

Tirar um código de `MELHORIAS` não é cosmético. O projeto some da tela de aprimoramentos (o laço
de `contexto_melhorias` percorre `MELHORIAS`, não os registros do grupo), o efeito para de ser
aplicado no fechamento (`projetos_novos_ativos` filtra por `setor__in=MELHORIAS`) e as medições
já gravadas somem dos relatórios (`medicao_publicada` descarta o código). Um grupo que pagou
R$ 16.000 pela célula fica sem o projeto, sem o efeito e sem o registro de ganho, sem nenhuma
mensagem.

Os três códigos novos entram como novas entradas de `MELHORIAS`, com `area`, `custo`, `efeito`,
`estatistica`, `precisa_linha` e `modulo_extra` coerentes com o catálogo: dosagem em "Produção"
com `precisa_linha=True`; centro regional em "Armazém" (precisa de escopo de **praça**, que a
dataclass `Melhoria` nas linhas 25-32 ainda não sabe representar — ver seção 5); valorização em
"Equipe" com `modulo_extra="pessoas"`.

Para a capacitação técnica muda só o texto e o efeito da entrada `Setor.TREINAMENTO` (linha 45),
que hoje diz "rende 7 pontos de satisfação em vez de 5. O treinamento continua a R$ 12.000". O
rótulo da enum ("Centro de treinamento") também passa a "Centro de capacitação técnica" —
rótulo, não valor.

O `COM_ARTE` (66-70) e o comentário acima dele (52-65) precisam ser revistos quando os
substitutos existirem: as artes `dosagem_inteligente.webp`, `armazenagem_regional.webp`,
`valorizacao.webp` e `capacitacao_tecnica.webp` já estão prontas em
`docs/prototipo-evolucao/aprimoramentos/assets/` e precisam ser copiadas para
`simulador_operacional/app/static/img/melhorias/` com o nome do código do setor — é assim que
`templates/partials/arte_melhoria_fabrica.html:14` monta o `src`.

Atenção ao nome `PONTOS_CENTRO = 2` (linha 21): ele é o bônus do centro de treinamento, que a
reformulação **elimina**. Não reaproveitar essa constante para os +2 da valorização; são coisas
diferentes que por acaso valem o mesmo número, e juntá-las produz um bug que só aparece quando
alguém mudar um dos dois.

### `simulador_operacional/app/templates/partials/melhorias_fabrica.html`

O template é genérico: itera `melhorias_da_fabrica` (linha 4), usa `item.codigo`, `item.nome`,
`item.ficha.efeito`, `item.ficha.estatistica` e `item.ficha.custo`, e mostra o seletor de linha
só quando `item.ficha.precisa_linha` (22-28). Projeto novo que caiba nesse molde não exige
mudança de template.

O que não cabe é o escopo por praça do centro de armazenagem regional: o bloco 22-28 só conhece
`linhas_melhorias`. Vai precisar de um seletor análogo de praça, e de um campo no modelo para
guardar a escolha (hoje só existe `linha = models.ForeignKey("app.Produto", ...)` em
`modelos_operacao.py:55`).

A inclusão de `partials/ganhos_melhorias.html` (linha 44) é o que exibe as medições; esse
parcial lê `ganho.nome` e os pares `(unidade, valor)` montados por `medicao_publicada`, e é por
ali que o problema de rótulo histórico chega à tela.

### `simulador_operacional/app/tests/test_melhorias_fabrica.py`

Os testes fixam os códigos atuais por nome. `test_dozes_projetos_ativam_e_registram_impactos_reais`
(linha 68) afirma, entre outras, `medicao[Setor.CELULA]["min nominais disponíveis"] == 400`
(129), `medicao[Setor.ESTANTES]["R$ de armazenagem evitada"] == 1080` (133) e
`medicao[Setor.RESERVA]["min recuperados"] == 800` (138).
`test_tela_de_aprimoramentos_mostra_as_doze_pecas_e_a_linha_escolhida` (143) conta doze peças e
verifica em 167 que `CELULA`, `ESTANTES` e `RESERVA` são exatamente os que não têm arte.

Esses testes são a rede que impede uma migração de apagar comportamento por engano. Se a
decisão for manter os antigos como legado (seção 3), eles continuam válidos quase inteiros e
ganham irmãos para os novos. Se for substituir de fato, cada `assertEqual` reescrito é uma
regra que alguém precisa ter ratificado — reescrever o teste para a implementação passar é
exatamente o que não se deve fazer aqui.

### Fechamento e consolidado

`simulador_operacional/app/management/commands/fechar_rodadas.py:845` grava
`{"compras": ..., "ganhos": medicao[grupo.pk]}` no campo `melhorias_fabrica`, que é um
`JSONField` em `simulador_operacional/app/models.py:600`. As chaves desse JSON são os **códigos
de setor**, escritos por `ganho()` (`melhorias_fabrica.py:85-90`, `medicoes.setdefault(str(setor), {})`).
É esse JSON que a seção seguinte trata.

## 3. Preservação dos registros históricos

Esta é a parte que não dá para refazer depois.

### O que está gravado hoje

Dois acervos, com naturezas distintas.

O primeiro são os registros relacionais: linhas de `ProjetoSetorialGrupo` com
`setor='celula'`, `'estantes'`, `'reserva'`, `'centro_treino'`, cada uma com `custo_aquisicao`,
`rodada_aquisicao`, `linha` e `contratado_por`. São o comprovante da compra.

O segundo são as medições de ganho, dentro de `melhorias_fabrica["ganhos"]` no consolidado da
rodada, com o código de setor como chave e unidades de medida como subchaves — "min nominais
disponíveis" para a célula, "R$ de armazenagem evitada" para as estantes, "min recuperados"
para a reserva. São o comprovante do efeito, congelado na rodada em que aconteceu. São JSON:
nenhuma `ForeignKey` os protege, nenhuma constraint os valida, e nada os reescreve
retroativamente a menos que alguém escreva um script para isso.

### O que acontece se alguém renomear os valores da enum

Trocar `CELULA = "celula"` por `DOSAGEM = "dosagem_inteligente"` sem mais nada produz um estrago
em três camadas, e nenhuma delas levanta exceção.

Os registros gravados viram órfãos. `ProjetoSetorialGrupo.setor` é um `CharField` com `choices`;
`choices` não é restrição de banco, e o Django não valida `choices` em `save()`. As linhas com
`'celula'` continuam lá, válidas no banco e inválidas no código. `get_setor_display()` devolve o
valor cru, `Setor('celula')` levanta `ValueError`, e o grupo some da tela de aprimoramentos
porque `contexto_melhorias` (`melhorias_fabrica.py:100-122`) itera sobre `MELHORIAS`, não sobre
o que o grupo tem.

A turma em andamento perde o efeito. `projetos_novos_ativos` (`melhorias_fabrica.py:73-82`)
filtra `setor__in=MELHORIAS`; sem `'celula'` no dicionário, o projeto comprado na R3 deixa de
contar na R4. O aluno pagou, a tela não mostra mais, o fechamento não aplica mais, e nenhuma
mensagem explica.

O relatório da turma encerrada passa a mentir — de duas formas opostas, ambas ruins. Se o
código sumiu de `MELHORIAS`, `medicao_publicada` (`melhorias_fabrica.py:93-97`) descarta a
entrada e o ganho simplesmente desaparece do relatório: a turma que economizou R$ 1.080 com as
estantes passa a não ter economizado nada. Se, em vez disso, alguém "aproveitar" o código antigo
para o projeto novo — manter a chave `'reserva'` apontando para a valorização —, então
`Setor(codigo).label` devolve o rótulo novo para uma medição antiga, e o relatório de 2026.1
passa a dizer que a turma comprou o Programa de valorização profissional. É a pior das
hipóteses: plausível, consistente e falsa.

Uma data migration que faça `UPDATE ... SET setor='dosagem_inteligente' WHERE setor='celula'`
tem o mesmo defeito, agravado: reescreve o passado e não deixa rastro do que foi reescrito. A
constraint `uniq_projeto_setor_grupo` não impede nada disso, porque não há colisão.

### Os caminhos possíveis

**(a) Renomear a enum e migrar os dados.** Um só conjunto de códigos, código limpo, nada de
legado. Em troca, o passado passa a dizer o que não aconteceu, e a turma em andamento tem o que
comprou trocado por outra coisa no meio da partida. Aceitável só se a decisão pedagógica
explícita for que célula e dosagem são a mesma coisa com nome novo — e, pelo que o catálogo
descreve, não são. Para a capacitação técnica, que é reformulação, esta opção é a correta: nada
a migrar, o código `centro_treino` continua e só o rótulo e o efeito mudam.

**(b) Manter os antigos como legado e acrescentar os novos.** A enum passa a ter 17 membros:
`celula`, `estantes`, `reserva` continuam, marcados como legado, e `dosagem_inteligente`,
`armazenagem_regional`, `valorizacao` entram ao lado. Os antigos saem da oferta — deixam de ser
contratáveis — mas continuam em `MELHORIAS`, o que preserva a tela, o fechamento e os
relatórios dos grupos que os compraram. O custo é um dicionário maior e a necessidade de um
filtro de "o que é oferecível nesta turma" separado de "o que é conhecido pelo sistema". Essa
separação não existe hoje: `MELHORIAS` acumula os dois papéis. É o caminho de menor risco, e é
o que recomendo como base.

**(c) Legado + camada de exibição versionada por catálogo.** Sobre (b), guarda-se em cada
`Jogo` (ou em `JogoConfig`) a versão do catálogo vigente, e a resolução do rótulo passa a
depender do par (código, versão). O relatório de uma turma de catálogo v1 mostra "Célula de
produção adicional"; a de v2 mostra "Sistema de dosagem inteligente"; ninguém vê o rótulo do
outro. Resolve o problema que (b) não resolve inteiramente — o relatório histórico fica certo
por construção, não por o código antigo ter sobrevivido. Custa um campo novo, uma migração de
dados para marcar as turmas existentes como v1, e uma função de rótulo no lugar de
`Setor(codigo).label` (hoje chamada em `melhorias_fabrica.py:95`).

**(d) Congelar o rótulo no momento da gravação.** Em vez de versionar, gravar o nome legível
junto da medição, no próprio JSON: `{"celula": {"_nome": "Célula de produção adicional",
"min nominais disponíveis": "400"}}`. O relatório antigo passa a não depender de enum nenhuma.
É a opção mais barata de todas para o acervo de medições, e a mais frágil para o acervo
relacional, que continua guardando só o código. Funciona bem **junto** de (b), mal sozinha.

Minha leitura: (b) imediatamente, porque é o que impede o dano e não depende de ratificação;
(c) quando houver a primeira turma de catálogo v2 rodando em paralelo com uma de v1, que é
quando o rótulo ambíguo começa a doer de verdade; (d) como complemento barato de (b) para as
medições novas, se quiserem reduzir a dependência futura da enum. (a) só para a capacitação
técnica.

Em qualquer dos caminhos, uma turma com rodadas já fechadas não deveria mudar de catálogo no
meio. A versão do catálogo é propriedade da turma, fixada na criação do jogo, não uma constante
global do código.

## 4. As regras novas, em forma implementável

O que segue traduz o catálogo em pontos de código. Os números são os do catálogo; o que o
catálogo não fixa está marcado na seção 5.

### `dosagem_inteligente` — −5% de consumo de insumos (R$ 16.000, escopo: uma linha)

O consumo de matéria-prima sai de `consumir_materia_prima_para_producao`
(`simulador_operacional/app/services/estoque.py:74-105`), que percorre a `ComposicaoProduto` e
baixa `item.quantidade_por_unidade * quantidade` de cada insumo. O teto de produção por insumo
sai de `maximo_produzivel_por_insumo` (mesmo arquivo, linha 108), chamado em
`services/producao.py:136`.

O ponto importante é que os dois precisam andar juntos. Se a redução for aplicada só na baixa,
o teto continua calculado pela composição cheia e o grupo é limitado por um insumo que não vai
mais gastar; se for aplicada só no teto, o grupo produz mais e o estoque fica negativo em
relação ao planejado. Ambas as funções precisam receber o fator da linha.

O catálogo é explícito em `descricao`: "Não modificar receita ou peso antes de ratificação".
Ou seja, a redução é um fator aplicado no consumo, não uma edição de `ComposicaoProduto`. O
peso do produto, que `services/logistica.py:141` deriva da soma da composição, não pode mudar —
senão o frete muda junto, o que ninguém pediu.

Medição a registrar: `ganho(medicoes, Setor.DOSAGEM_INTELIGENTE, "kg de insumo economizados", ...)`
e, se quiserem o valor, "R$ de insumo economizado" com o custo do insumo. O par segue o padrão
de `Setor.BAIA_MP` em `fechar_rodadas.py:108`.

### `armazenagem_regional` — taxa da praça de 2% para 1,5% (R$ 8.500, escopo: uma praça)

A taxa de 2% é `CUSTO_ARMAZENAGEM_PERCENT` (`simulador_operacional/app/parametros.py:144`) e
incide em `custo_armazenagem_produtos` (`services/operacao_piloto.py:358-369`). Repare na forma
atual: o laço de `lotes_armazenagem` soma o estoque interno e separa `valor_elegivel` para os
produtos de `PRODUTOS_ELEGIVEIS = {"A", "C"}` (linha 46); logo abaixo, na linha 366, o estoque
**na praça** entra em `valor_estoque` e não entra em `valor_elegivel` nenhum. Ou seja: hoje o
estoque na praça paga a taxa cheia e nenhum desconto o alcança.

É exatamente aí que o centro regional encaixa. A função precisa devolver uma terceira base — o
valor elegível **na praça selecionada**, filtrado por `PRODUTOS_ELEGIVEIS` — e o desconto de
25% sobre a taxa desse recorte sai em `efeitos_armazenagem` (`operacao_piloto.py:372-380`), no
mesmo formato de `DESCONTO_ARMAZENAGEM` (linha 45), que já faz isso para o estoque interno.

Falta o escopo: `estoque_na_praca` (`services/estoque_praca.py:11`) devolve todos os envios com
`estoque_local=True`, sem recorte de praça. O filtro por praça escolhida precisa existir, e a
praça escolhida precisa estar gravada no projeto — ver seção 5.

Medição: "R$ de armazenagem evitada", a mesma unidade que `ESTANTES` e `BAIA_MP` já usam
(`fechar_rodadas.py:108` e `:742`), o que mantém o relatório coerente.

### `valorizacao` — +2 pontos com produção efetiva e carga entre 65% e 80% (R$ 7.000)

Entra em `_variacao_satisfacao` (`services/operacao_piloto.py:292-318`), que é onde a ergonomia
(302) e o centro de treinamento (306) já operam. O padrão a seguir é o da ergonomia: ajustar o
`indice_base`, chamar `ganho()` com a diferença **depois do teto** (`limite(indice_base + X) -
limite(indice_base)`, linha 305) e só então compor o `indice_final`. Fazer diferente registra
ganho que o teto de 100 comeu, e o relatório passa a somar pontos que o aluno não recebeu.

Duas condições, e elas não são a mesma. A carga entre 65% e 80% vem do parâmetro `carga` que a
função já recebe, calculado por `carga_planejada` (`operacao_piloto.py:253`). A produção
efetiva, não: `carga_planejada` trabalha sobre `quantidade_planejada` (linha 259) e só olha o
produzido quando recebe `somente_linhas_operadas=True` (267). Planejar carga de 70% e produzir
zero satisfaz a faixa e não satisfaz "produção efetiva" — a condição de produção precisa de
leitura própria sobre `Producao.quantidade_produzida`.

A `descricao` do catálogo pede explicitamente um teste: "respeitar teto de 100 e testar
incentivo a ociosidade". A faixa 65-80% premia carga baixa, e o `pontos_por_carga`
(`operacao_piloto.py:285-289`) já dá +2 para qualquer carga até 80%. Somados, são +4 para quem
produz pouco. Vale um teste que compare a satisfação de um grupo a 70% com a de um grupo a 90%
e verifique se o resultado é o pretendido, antes de soltar isso numa turma.

Medição: "pontos de satisfação", a mesma unidade de `ERGONOMIA` e `TREINAMENTO`.

### `capacitacao_tecnica` — treinamento de R$ 12.000 para R$ 9.000, mantendo +5 (R$ 7.000)

A mudança mais contida das quatro, e a única que é reformulação.

`CUSTO_TREINAMENTO = Decimal("12000")` está em `services/operacao_piloto.py:41` e é debitado em
`comprar_treinamento` (linha 94-101). Com o projeto ativo, o custo passa a R$ 9.000 — o que
significa que o custo deixa de ser constante e passa a depender do grupo, porque hoje a função
nem consulta `projetos_novos_ativos`.

O efeito inverte: hoje `PONTOS_TREINAMENTO = 5` (linha 42) é o base e
`if treinamento and Setor.TREINAMENTO in projetos: ajuste_treinamento += PONTOS_CENTRO` (306-308)
leva a 7. Na v2 o projeto **não** soma pontos; o bloco 306-308 sai. Os +5 continuam vindo do
treinamento avulso, com ou sem projeto. É uma remoção de código, não um ajuste de número.

Medição: a unidade atual, "pontos de satisfação", deixa de fazer sentido, porque o projeto
passa a não gerar ponto nenhum. A medição natural é "R$ de treinamento economizado" (R$ 3.000
por rodada em que o grupo contratar treinamento), e a `estatistica` da entrada em `MELHORIAS`
(`melhorias_fabrica.py:45`) precisa acompanhar. As medições antigas gravadas sob
`centro_treino` com a unidade "pontos de satisfação" continuam no JSON das rodadas fechadas e
continuam corretas para aquelas rodadas — mais um motivo para a camada de exibição da seção 3
resolver por versão, e não por código.

## 5. Pendente de ratificação do Dr. Pio

O catálogo descreve efeito e preço. Não descreve o seguinte, e implementar por conta própria
seria engenharia onde devia haver transcrição.

**Escopo por praça do centro de armazenagem regional.** O catálogo diz "uma praça selecionada"
e o modelo só tem `linha` (`modelos_operacao.py:55`). Falta saber se a praça é escolhida na
contratação e fica fixa, como a linha, ou se pode mudar de rodada em rodada — e, se fixa, o que
acontece quando o grupo deixa de ter estoque naquela praça. Nada disso está na documentação.

**Interação entre dosagem inteligente e automação.** O ferramental de troca rápida soma +8 p.p.
à capacidade de uma linha e é compatível com os +15% da automação
(`melhorias_fabrica.py:36` e `services/infraestrutura.py:35-38`). Se a dosagem pode conviver na
mesma linha com os outros projetos de linha, e se os efeitos se somam ou se multiplicam, não
está dito.

**Valorização e o incentivo a ociosidade.** O próprio catálogo manda testar, o que significa que
o desenho não está fechado. Se o teste mostrar que a faixa 65-80% recompensa quem produz pouco
mais do que quem produz bem, a faixa, o bônus ou a condição de produção efetiva precisam ser
revistos — e essa revisão é dele, não nossa.

**Definição de "produção efetiva".** Qualquer unidade produzida? Produção acima de um piso?
Todas as linhas ou pelo menos uma? Da forma como está, o texto comporta três implementações com
resultados diferentes.

**Migração de turmas em andamento.** Se uma turma com rodadas fechadas pode passar a v2 no meio
da partida — minha recomendação técnica é que não, mas a decisão é pedagógica.

**Destino dos três projetos substituídos na oferta.** Que eles saiam do catálogo oferecido é o
que a revisão diz. Que eles continuem existindo no sistema como legado é decisão técnica, e
essa eu tomo: é o que preserva as turmas antigas.

Separando o que é nosso: `max_length` do campo `setor`, manter os antigos na enum como legado,
onde cada cálculo entra no fechamento, qual unidade de medição registrar, e a forma da camada
de rótulo. Isso é implementação. O resto acima espera ratificação.
