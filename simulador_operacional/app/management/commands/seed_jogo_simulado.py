# -*- coding: utf-8 -*-
"""Monta uma turma de demonstracao JA EM ANDAMENTO, para avaliacao do sistema.

O `seed_turma_demo` entrega uma turma de largada: tres equipes, nada decidido,
rodada 1 por abrir. Serve para ensaiar o fluxo, nao para avaliar o produto --
quem abre o painel do professor ve ranking vazio, relatorio sem serie
historica, tela de aprimoramentos sem um projeto contratado e todos os modulos
opcionais desligados.

Este comando monta o outro cenario: oito equipes, seis rodadas FECHADAS com
decisoes de verdade e a setima aberta, com parte da turma ja submetida. Tudo
que o professor olha tem conteudo.

As rodadas sao fechadas pelo `fechar_rodadas`, o mesmo comando que o cron da
turma executa. Nenhum resultado e gravado a mao: a rodada nasce com prazo no
futuro, as equipes registram as decisoes pelos mesmos services que as telas
usam, o prazo e recuado e o fechamento apura. O que o professor ve e o que o
jogo produziu -- se a regra mudar, o seed muda com ela.

Nao e idempotente: use `--reset` para apagar a turma de mesmo nome e recriar.
Rodar duas vezes sem `--reset` e recusado, porque somar uma segunda tentativa
sobre a primeira daria uma turma com rodadas fechadas duas vezes.

Nao tem `--dry-run`: sem executar o fechamento nao ha o que verificar, e
simular o fechamento em memoria seria uma segunda regra de negocio -- o que
este comando existe justamente para nao fazer.
"""

import secrets
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from app.models import (
    AplicacaoFinanceiraGrupo,
    AuditoriaSubmissaoRodada,
    CEOGrupoRodada,
    Cidade,
    ComposicaoProduto,
    CompraMateriaPrima,
    DemandaCidadeProduto,
    Decisao,
    Distribuicao,
    EstoqueMateriaPrima,
    GameConfig,
    Grupo,
    Investimento,
    Jogo,
    Producao,
    Produto,
    Rodada,
    User,
    default_ranking_pesos,
)
from app.modelos_operacao import ProjetoSetorialGrupo
from app.parametros import CUSTO_MAQUINA, CUSTO_OPERADOR_POR_RODADA
from app.services.estoque import estoque_disponivel_produto
from app.services.infraestrutura import capacidade_frete_kg
from app.services.investimentos import impedimento_para_investir
from app.services.logistica import calcular_frete_materia_prima
from app.services.melhorias_fabrica import MELHORIAS, Setor
from app.services.operacao_piloto import (
    CUSTO_AQUISICAO_ARMAZENAGEM,
    CUSTO_TREINAMENTO,
    # Privado de proposito, e reusado de proposito: e a UNICA escrita do
    # debito de uma contratacao (caixa + ResultadoFinanceiro). Reescrever as
    # quatro linhas aqui criaria uma segunda versao da mesma regra, que
    # divergiria calada na primeira mudanca de 7.5.
    _debitar_compra,
    comprar_treinamento,
    contratar_armazenagem,
    contratar_projeto_setorial,
)
from app.services.pesquisa_mercado import comprar_pesquisa
from app.services.producao import garantir_capacidades_grupo
from app.services.suprimentos import limite_de_compra

NOME_PADRAO = "Turma Simulada"


def dominio_da_turma(nome):
    """Dominio de e-mail derivado do nome da turma.

    O e-mail e unico no modelo de usuario. Com dominio fixo, a segunda turma
    simulada do mesmo banco batia em `UNIQUE USUARIOS.email_usuario` no CEO
    da primeira equipe -- e `--nome` existe justamente para montar dois
    cenarios lado a lado.
    """
    slug = "".join(letra for letra in nome.lower() if letra.isalnum()) or "simulado"
    return f"{slug}.orion"

# O preco de venda nao esta no catalogo: a equipe o define a cada envio. A
# referencia e o custo de insumo da composicao do 6.1, com margem -- assim o
# seed acompanha o catalogo em vez de fixar numeros que envelhecem junto com
# os precos das MPs.
#
# A margem cobre mais que o insumo. Sobre a receita ainda saem a folha de
# R$ 144.000 por rodada (80 operadores do 13.4 a R$ 1.800 do 14.3), o frete
# dos dois sentidos (7.2 e 9.2a) e os 2% de armazenagem do 6.4/7.4. Com 45%
# de margem as oito equipes fechavam a simulacao no vermelho e o ranking
# virava uma disputa de quem perde menos, que nao e o que o professor quer
# avaliar.
MARGEM_REFERENCIA = Decimal("2.40")

# A equipe simulada nao quebra o caixa comprando insumo: reserva a folha da
# rodada (14.3) antes de decidir quanto compra. Aluno de verdade erra isso; o
# cenario de avaliacao, nao -- oito equipes insolventes na rodada 3 nao
# mostrariam nada do resto do sistema.
FOLGA_FOLHA = Decimal("1.6")


@dataclass(frozen=True)
class Estrategia:
    """Como uma equipe joga, do inicio ao fim da simulacao.

    O ranking do 12 e multicriterio: oito equipes com a mesma politica dao
    oito scores quase iguais e um podio decidido por arredondamento. Cada
    campo abaixo empurra um eixo diferente -- o orcamento de insumos move o
    volume vendido e com ele o SD e o DF, o preco move a margem do DF, a
    praca move o DS3 (envio ate 1.000 km) e o frete, a retencao de acabado
    move o EE, e projeto e treinamento movem a capacidade e a satisfacao.
    Com os oito perfis abaixo o score da ultima rodada fechada abre cerca de
    vinte pontos, que e o que faz o podio significar algo.
    """

    rotulo: str
    # Orcamento de insumos por rodada, como fracao do capital inicial do 5.
    #
    # O gargalo nao e a linha, e o dinheiro: rodar as 40 maquinas do 13.4 a
    # plena capacidade consome mais de R$ 11 milhoes de MP por rodada contra
    # o caixa de R$ 1 milhao do 5. Logo a decisao que separa uma equipe da
    # outra e quanto ela poe em estoque -- a producao vem depois, limitada
    # pelo insumo que chegou (13.11).
    #
    # Por que fracao do capital INICIAL e nao do caixa do momento: a receita
    # do 7.3/9.2 so entra no fechamento, entao na hora de comprar o caixa
    # esta no fundo do ciclo. Comprar "o que o caixa de hoje permite" fazia a
    # turma inteira alternar rodada rica e rodada pobre -- serrote de duas
    # rodadas em todas as oito equipes, com metade do calendario pagando
    # folha sem produzir nada. Orcamento fixo mantem a fabrica rodando toda
    # rodada, que e o regime em que o professor consegue ler o relatorio.
    insumos: Decimal
    # Multiplicador sobre o preco de referencia. O fechamento compara o preco
    # com a MEDIA da praca (faixas de `calcular_peso_preco`), entao o que
    # decide a fatia e este fator relativo aos das outras equipes.
    preco: Decimal
    pracas: tuple
    # Fracao do acabado que a equipe expede. Abaixo de 1 ela retem produto na
    # fabrica -- paga os 2% de armazenagem do 6.4 e derruba o giro do eixo EE
    # (12.3.3), que fica em 100 para quem expede tudo. Sem nenhuma equipe
    # retendo, o EE entra com o mesmo valor nas oito e 15% do peso do ranking
    # deixa de distinguir.
    expedicao: Decimal = Decimal("1")
    # Orcamento de campanha POR PRACA: o 14.1.1 mede o Mc por cidade, e
    # investimento sem praca nao entra em conta nenhuma.
    marketing: Decimal = Decimal("0")
    # (setor, codigo do produto da linha ou "") contratados na rodada 2.
    projetos: tuple = ()
    treina: bool = False
    armazenagem: bool = False
    aplicacao: Decimal = Decimal("0")
    maquinas: int = 0
    pesquisa: bool = False
    # Rodada em que a equipe nao decide nada -- cai no 11.2/RN-04 e o
    # professor ve a multa de 10% no relatorio.
    rodada_ausente: int = 0


# Nomes de estrela, na linha do `seed_turma_demo` (Vega, Lira, Rigel).
EQUIPES = (
    ("Vega", ("Ana", "Bruno"), Estrategia(
        rotulo="preco agressivo, volume alto",
        insumos=Decimal("0.36"), preco=Decimal("0.82"),
        pracas=("São Paulo", "Rio de Janeiro", "Recife"),
        marketing=Decimal("10000"), pesquisa=True,
    )),
    ("Lira", ("Carla", "Diego"), Estrategia(
        rotulo="conservadora, estoque enxuto",
        insumos=Decimal("0.12"), preco=Decimal("1.10"),
        pracas=("João Pessoa", "Recife"),
        marketing=Decimal("2000"),
    )),
    ("Rigel", ("Elisa", "Fabio"), Estrategia(
        rotulo="investe pesado em melhorias de fabrica",
        insumos=Decimal("0.40"), preco=Decimal("1.00"),
        pracas=("Recife", "Fortaleza", "São Paulo"),
        marketing=Decimal("5000"),
        projetos=((Setor.TROCA_RAPIDA, "A"), (Setor.ARMAZENAGEM_REGIONAL, ""),
                  (Setor.CONSOLIDACAO, ""), (Setor.CAPACITACAO, "")),
        treina=True, armazenagem=True,
    )),
    ("Antares", ("Gabriela", "Hugo"), Estrategia(
        rotulo="nao investe, acumula estoque",
        insumos=Decimal("0.26"), preco=Decimal("1.00"),
        pracas=("Recife", "Maceió"),
        expedicao=Decimal("0.55"),
        aplicacao=Decimal("250000"),
    )),
    ("Altair", ("Iara", "Joao"), Estrategia(
        rotulo="expansao de parque, muitas pracas",
        insumos=Decimal("0.40"), preco=Decimal("0.95"),
        pracas=("São Paulo", "Rio de Janeiro", "Goiânia", "Belém"),
        marketing=Decimal("6000"), maquinas=4,
        projetos=((Setor.DOSAGEM, "A"),),
    )),
    ("Bellatrix", ("Lucas", "Marina"), Estrategia(
        rotulo="foco regional, logistica barata",
        insumos=Decimal("0.30"), preco=Decimal("0.90"),
        pracas=("João Pessoa", "Recife", "Fortaleza", "Maceió"),
        marketing=Decimal("3000"),
        projetos=((Setor.DOCAS, ""), (Setor.ROTAS, ""), (Setor.BAIA_MP, "")),
    )),
    ("Canopus", ("Nina", "Otavio"), Estrategia(
        rotulo="premium, preco alto e volume baixo",
        insumos=Decimal("0.16"), preco=Decimal("1.18"),
        pracas=("São Paulo", "Porto Alegre"),
        expedicao=Decimal("0.75"),
        marketing=Decimal("10000"),
        projetos=((Setor.MANUTENCAO, "C"), (Setor.INVENTARIO, ""),
                  (Setor.ERGONOMIA, ""), (Setor.VALORIZACAO, "")),
        treina=True, pesquisa=True,
    )),
    ("Sirius", ("Paula", "Rafael"), Estrategia(
        rotulo="desorganizada, perde uma rodada",
        insumos=Decimal("0.45"), preco=Decimal("1.05"),
        pracas=("Aracaju", "São Paulo"),
        rodada_ausente=4,
    )),
)


class Command(BaseCommand):
    help = (
        "Cria uma turma de demonstracao com rodadas ja fechadas e a atual "
        "aberta. Nao e idempotente: use --reset para recriar."
    )

    def add_arguments(self, parser):
        parser.add_argument("--nome", default=NOME_PADRAO)
        parser.add_argument(
            "--equipes", type=int, default=8,
            help=f"Quantas equipes criar (1 a {len(EQUIPES)}).",
        )
        parser.add_argument(
            "--rodadas", type=int, default=15,
            help="Rodadas do ciclo gravadas na GameConfig.",
        )
        parser.add_argument(
            "--rodada-atual", type=int, default=7,
            help="Rodada que fica ABERTA. As anteriores sao jogadas e fechadas.",
        )
        parser.add_argument(
            "--horas-prazo", type=int, default=6,
            help="Prazo da rodada aberta, em horas a partir de agora.",
        )
        parser.add_argument(
            "--senha", default=None,
            help="Senha de todas as contas. Sem isto, uma e gerada e impressa.",
        )
        parser.add_argument(
            "--reset", action="store_true",
            help="Apaga antes a turma de mesmo nome, se existir.",
        )
        parser.add_argument(
            "--forcar-fechamento", action="store_true",
            help=(
                "Segue mesmo havendo rodada vencida em OUTRA turma. O "
                "fechamento nao filtra por turma: sem isto, o comando para."
            ),
        )

    def handle(self, *args, **opcoes):
        nome = opcoes["nome"]
        rodadas = opcoes["rodadas"]
        atual = opcoes["rodada_atual"]
        quantas = opcoes["equipes"]

        if rodadas > 12:
            # O RN-02 do 5 escreve "maximo de 12". O teto do sistema subiu
            # para 15 em 07/12/2026, a pedido e ainda sem ratificacao do Dr.
            # Pio -- ver o comentario em GameConfig.numero_rodadas. A tela de
            # configuracao aceita 15; o aviso fica para o ciclo nao passar
            # por numero do documento.
            self.stdout.write(self.style.WARNING(
                f"  {rodadas} rodadas: o RN-02 do 5 escreve 12. O sistema "
                "aceita ate 15 por decisao ainda nao ratificada."
            ))
        if not 1 <= quantas <= len(EQUIPES):
            self.stderr.write(f"--equipes aceita de 1 a {len(EQUIPES)}.")
            return
        if not 1 <= atual <= rodadas:
            self.stderr.write("--rodada-atual tem de estar dentro de --rodadas.")
            return

        # Antes do `--reset`: abortar depois de apagar a turma deixaria o
        # banco sem o que havia e sem o que se pediu.
        #
        # O `fechar_rodadas` varre TODA rodada vencida, de qualquer turma --
        # na turma ele roda de segundo em segundo, e filtrar por jogo nunca
        # fez sentido lá. Aqui ele e chamado seis vezes seguidas: se o banco
        # tem uma rodada de outra turma com prazo estourado, ela fecharia de
        # carona, com resultado apurado sobre decisoes que ninguem revisou.
        alheias = Rodada.objects.filter(
            fechada=False, fim__lte=timezone.now()
        ).exclude(jogo__nome=nome)
        if alheias.exists() and not opcoes["forcar_fechamento"]:
            self.stderr.write(
                "Ha rodada vencida e nao fechada em outra turma: "
                + ", ".join(
                    f"{r.jogo.nome if r.jogo else 'sem turma'} R{r.numero}"
                    for r in alheias.select_related("jogo")
                )
                + ". O fechamento as fecharia junto. Feche-as antes, ou use "
                "--forcar-fechamento se for isso que você quer."
            )
            return

        if opcoes["reset"]:
            self.remover_turma(nome)
        if Jogo.objects.filter(nome=nome).exists():
            self.stderr.write(f'Ja existe a turma "{nome}". Use --reset para recriar.')
            return

        # O catalogo do 6, 7, 8 e 9 e comum a todas as turmas.
        call_command("seed_dados_base")

        senha = opcoes["senha"] or secrets.token_urlsafe(9)
        config, jogo, gamemaster, equipes = self.montar_turma(nome, rodadas, senha, quantas)

        produtos = list(Produto.objects.filter(ativo=True).order_by("codigo"))
        precos = {
            produto.codigo: (
                produto.custo_unitario_estimado * MARGEM_REFERENCIA
            ).quantize(Decimal("1"))
            for produto in produtos
        }
        demandas = {
            (demanda.cidade_id, demanda.produto_id): demanda.demanda_maxima
            for demanda in DemandaCidadeProduto.objects.all()
        }
        composicoes = defaultdict(list)
        for item in ComposicaoProduto.objects.select_related("materia_prima", "produto"):
            composicoes[item.produto.codigo].append(
                (item.materia_prima, item.quantidade_por_unidade)
            )

        for numero in range(1, atual + 1):
            aberta = numero == atual
            rodada = self.abrir_rodada(jogo, numero, equipes, opcoes["horas_prazo"])
            for indice, (grupo, ceo, estrategia) in enumerate(equipes):
                ultima = indice == len(equipes) - 1
                if numero == estrategia.rodada_ausente:
                    continue  # 11.2: a equipe some da rodada e leva a multa.
                # Na rodada aberta a turma fica nos tres estados que o
                # professor acompanha: submetida, decidida mas nao submetida,
                # e sem nenhuma decisao -- a ultima equipe nem abriu o painel.
                if aberta and ultima:
                    continue
                self.jogar_rodada(
                    grupo, ceo, estrategia, rodada, produtos, precos, demandas, composicoes
                )
                if not aberta or indice < len(equipes) // 2:
                    self.submeter(grupo, ceo, rodada)
            if not aberta:
                self.fechar(rodada)

        self.relatar(nome, config, jogo, gamemaster, equipes, atual, senha, opcoes["senha"])

    # -- montagem -----------------------------------------------------------

    @transaction.atomic
    def montar_turma(self, nome, rodadas, senha, quantas):
        dominio = dominio_da_turma(nome)
        config = GameConfig.objects.create(
            numero_rodadas=rodadas,
            ranking_pesos=default_ranking_pesos(),
            # Todos os opcionais ligados: o cenario existe para o professor
            # exercitar cada funcionalidade, e com eles desligados as telas de
            # aprimoramentos, satisfacao e pesquisa ficam inacessiveis.
            infraestrutura=True,
            pessoas=True,
            eventos_estendidos=True,
            pesquisa_mercado=True,
        )
        jogo = Jogo.objects.create(nome=nome, config=config)

        gamemaster = User.objects.create_user(
            email_usuario=f"professor@{dominio}",
            nome_usuario="Professor (gamemaster)",
            password=senha,
            tipo_usuario="gamemaster",
        )

        equipes = []
        for estrela, operadores, estrategia in EQUIPES[:quantas]:
            grupo = Grupo.objects.create(
                nome=f"Equipe {estrela}",
                jogo=jogo,
                capital=config.capital_inicial,
                estoque=config.estoque_inicial,
                maquinas_a=config.maquinas_iniciais_a,
                maquinas_b=config.maquinas_iniciais_b,
                maquinas_c=config.maquinas_iniciais_c,
                maquinas=(
                    config.maquinas_iniciais_a
                    + config.maquinas_iniciais_b
                    + config.maquinas_iniciais_c
                ),
                trabalhadores=config.trabalhadores_iniciais,
            )
            apelido = estrela.lower()
            # 3: o CEO e "o unico autorizado a submeter". Os dois operadores
            # existem para a tela de equipe nao mostrar grupo de uma pessoa.
            ceo = User.objects.create_user(
                email_usuario=f"ceo.{apelido}@{dominio}",
                nome_usuario=f"CEO {estrela}",
                password=senha,
                tipo_usuario="lider_grupo",
            )
            grupo.membros.add(ceo)
            for ordem, primeiro_nome in enumerate(operadores, start=1):
                grupo.membros.add(User.objects.create_user(
                    email_usuario=f"{primeiro_nome.lower()}.{apelido}@{dominio}",
                    nome_usuario=f"{primeiro_nome} ({estrela})",
                    password=senha,
                    tipo_usuario="membro_grupo",
                ))
            grupo.lider = ceo
            grupo.save(update_fields=["lider"])
            # 13.4/RN-02: o parque de largada existe antes de alguem decidir.
            garantir_capacidades_grupo(grupo)
            equipes.append((grupo, ceo, estrategia))
        return config, jogo, gamemaster, equipes

    def abrir_rodada(self, jogo, numero, equipes, horas_prazo):
        """Abre a rodada com prazo no futuro.

        O prazo tem de estar a frente mesmo nas rodadas que vao fechar logo
        depois: os services de contratacao recusam decisao fora da rodada
        aberta, e e isso que se quer -- as decisoes do seed passam pela mesma
        porta que as da turma.
        """
        rodada = Rodada.objects.create(
            jogo=jogo, numero=numero, fim=timezone.now() + timedelta(hours=horas_prazo)
        )
        for grupo, ceo, _ in equipes:
            CEOGrupoRodada.objects.create(grupo=grupo, rodada=numero, usuario=ceo)
        return rodada

    def fechar(self, rodada):
        """Recua o prazo e deixa o `fechar_rodadas` apurar.

        O fechamento seleciona pelo prazo vencido, nao por argumento. Recuar o
        `fim` e o que a passagem do tempo faria na turma.
        """
        Rodada.objects.filter(pk=rodada.pk).update(fim=timezone.now() - timedelta(minutes=1))
        call_command("fechar_rodadas")

    # -- decisoes de uma rodada ---------------------------------------------

    def jogar_rodada(self, grupo, ceo, estrategia, rodada, produtos, precos, demandas, composicoes):
        """Registra as decisoes da equipe, na ordem em que a tela permite.

        A ordem nao e estetica. A producao vem antes da distribuicao porque o
        fechamento expede DEPOIS de produzir (11.3.b), e a compra de MP vem
        depois dos envios porque o desconto de frete de retorno do 7.2.1 conta
        o peso ja remetido para a cidade do fornecedor. A submissao e a
        ultima: com ela gravada, todo service de contratacao passa a recusar.
        """
        grupo.refresh_from_db()
        producoes = self.ordenar_producao(grupo, estrategia, rodada, produtos, composicoes)
        self.distribuir(grupo, estrategia, rodada, produtos, precos, demandas, producoes)
        self.investir(grupo, estrategia, rodada)
        self.contratar(grupo, ceo, estrategia, rodada)
        self.comprar_insumos(grupo, estrategia, rodada, produtos, composicoes)

    @staticmethod
    def capacidades(grupo, rodada_numero, produtos):
        from app.views import capacidade_disponivel_produto_rodada

        return {
            produto: capacidade_disponivel_produto_rodada(grupo, produto, rodada_numero)[1]
            for produto in produtos
        }

    @staticmethod
    def insumo_para_capacidade_cheia(capacidades, composicoes):
        """Quanto de cada MP as tres linhas consomem rodando cheias (6.1)."""
        necessidade = defaultdict(Decimal)
        for produto, capacidade in capacidades.items():
            for materia, por_unidade in composicoes[produto.codigo]:
                necessidade[materia] += Decimal(por_unidade) * capacidade
        return necessidade

    def ordenar_producao(self, grupo, estrategia, rodada, produtos, composicoes):
        """Ordem de producao por linha, no que o insumo em estoque sustenta.

        O limite e calculado para as tres linhas JUNTAS, nao linha por linha.
        `maximo_produzivel_por_insumo` responde "quanto de A o estoque da se
        todo o estoque for para A" -- somar as tres respostas pediria MP1 tres
        vezes, e o fechamento produziria A inteiro e deixaria B e C em falta
        (13.11). A fracao abaixo e a maior que as tres linhas suportam ao
        mesmo tempo: o menor quociente entre saldo e consumo a capacidade
        cheia, sobre todas as MPs da composicao.
        """
        capacidades = self.capacidades(grupo, rodada.numero, produtos)
        necessidade = self.insumo_para_capacidade_cheia(capacidades, composicoes)
        saldos = {
            estoque.materia_prima_id: estoque.quantidade_kg
            for estoque in EstoqueMateriaPrima.objects.filter(grupo=grupo)
        }
        fracao = min(
            (saldos.get(materia.pk, Decimal("0")) / kg for materia, kg in necessidade.items() if kg > 0),
            default=Decimal("0"),
        )
        fracao = min(fracao, Decimal("1"))

        planejado = {}
        for produto in produtos:
            quantidade = int(Decimal(capacidades[produto]) * fracao)
            if quantidade <= 0:
                continue
            # 11.3.b/13.7: aqui so se registra a ordem. Quem produz, apura
            # custo e baixa insumo e o fechamento.
            Producao.objects.create(
                grupo=grupo, produto=produto, rodada=rodada.numero,
                quantidade_planejada=quantidade,
            )
            planejado[produto.codigo] = quantidade
        return planejado

    def distribuir(self, grupo, estrategia, rodada, produtos, precos, demandas, producoes):
        """Envios da rodada: o estoque de hoje mais o que vai sair da linha.

        O teto por praca e a demanda maxima do 9.1. Mandar acima disso paga
        frete por carga que volta como sobra -- aluno faz, o cenario de
        avaliacao nao, senao as oito equipes empatariam em prejuizo de frete.
        """
        cidades = {
            cidade.nome: cidade
            for cidade in Cidade.objects.filter(nome__in=estrategia.pracas)
        }
        for produto in produtos:
            restante = int(
                (
                    estoque_disponivel_produto(grupo, produto)
                    + producoes.get(produto.codigo, 0)
                )
                * estrategia.expedicao
            )
            for nome in estrategia.pracas:
                cidade = cidades.get(nome)
                if cidade is None or restante <= 0:
                    continue
                quantidade = min(restante, demandas.get((cidade.pk, produto.pk), 0))
                if quantidade <= 0:
                    continue
                # 11.3.b: o frete e a baixa do acabado saem no fechamento.
                Distribuicao.objects.create(
                    grupo=grupo, produto=produto, cidade=cidade, rodada=rodada.numero,
                    quantidade=quantidade,
                    preco_unitario=(precos[produto.codigo] * estrategia.preco).quantize(
                        Decimal("0.01")
                    ),
                    custo_transporte=Decimal("0"),
                )
                restante -= quantidade

    def investir(self, grupo, estrategia, rodada):
        """Marketing todas as rodadas; parque e aplicacao so na rodada 2.

        Maquina e operador entram uma vez: o 14.2.1 limita a expansao a 50%
        do parque inicial, e repetir a compra a cada rodada bateria no teto e
        passaria o resto da simulacao com investimento recusado.
        """
        # 14.1.1: o Mc e por praca. Uma campanha sem cidade nao aparece em
        # conta nenhuma -- `fator_marketing` filtra por `cidade`.
        for cidade in Cidade.objects.filter(nome__in=estrategia.pracas):
            if estrategia.marketing > 0:
                self.registrar_investimento(
                    grupo, rodada, "marketing", estrategia.marketing, cidade=cidade,
                )
        if rodada.numero != 2:
            return
        if estrategia.maquinas:
            self.registrar_investimento(
                grupo, rodada, "maquinas",
                CUSTO_MAQUINA * estrategia.maquinas, quantidade=estrategia.maquinas,
            )
            # 14.2.3: maquina sem os dois operadores fica parada. O 14.3 nao
            # cobra taxa de contratacao -- o custo e a folha, por rodada.
            self.registrar_investimento(
                grupo, rodada, "rh", Decimal("0"),
                quantidade=estrategia.maquinas * 2,
            )
        if estrategia.aplicacao > 0 and grupo.capital > estrategia.aplicacao:
            Investimento.objects.create(
                grupo=grupo, rodada=rodada.numero, categoria="financeiro",
                operacao_financeira="aplicar", valor=estrategia.aplicacao,
                rodada_ativacao=rodada.numero, processado=True,
            )
            aplicacao, _ = AplicacaoFinanceiraGrupo.objects.get_or_create(grupo=grupo)
            aplicacao.saldo_aplicado += estrategia.aplicacao
            aplicacao.save(update_fields=["saldo_aplicado", "data_atualizacao"])
            grupo.capital -= estrategia.aplicacao
            grupo.save(update_fields=["capital"])

    def registrar_investimento(self, grupo, rodada, categoria, valor, quantidade=1, cidade=None):
        ordem = Investimento(
            grupo=grupo, rodada=rodada.numero, categoria=categoria,
            quantidade=quantidade, valor=valor, cidade=cidade,
            # 14.2: maquina e pessoal entram na rodada seguinte; marketing
            # vale na propria rodada.
            rodada_ativacao=rodada.numero + 1 if categoria in {"maquinas", "rh"} else rodada.numero,
            processado=categoria == "marketing",
        )
        if impedimento_para_investir(grupo, ordem) or grupo.capital < valor:
            return None
        ordem.save()
        if valor > 0:
            _debitar_compra(grupo, rodada.numero, valor)
        return ordem

    def contratar(self, grupo, ceo, estrategia, rodada):
        """Melhorias, treinamento e pesquisa, pelos services das telas.

        Os services recusam o que a regra recusa (modulo desligado, projeto
        repetido, caixa curto) e nao ha por que tratar aqui: o seed quer o
        mesmo resultado que o clique do CEO produziria. Por isso a excecao e
        engolida -- equipe sem caixa simplesmente nao contrata, como em sala.
        """
        from django.core.exceptions import ValidationError

        if rodada.numero == 2:
            if estrategia.armazenagem and grupo.capital > CUSTO_AQUISICAO_ARMAZENAGEM:
                try:
                    contratar_armazenagem(grupo=grupo, rodada=rodada, usuario=ceo)
                except ValidationError:
                    pass
            for setor, codigo_linha in estrategia.projetos:
                if ProjetoSetorialGrupo.objects.filter(grupo=grupo, setor=setor).exists():
                    continue  # uniq_projeto_setor_grupo
                linha = (
                    Produto.objects.filter(codigo=codigo_linha).values_list("pk", flat=True).first()
                    if codigo_linha else None
                )
                # O centro de armazenagem regional escolhe praca, nao linha:
                # a primeira praca da estrategia, que e onde a equipe vende.
                praca = None
                if MELHORIAS[setor].precisa_praca and estrategia.pracas:
                    praca = (
                        Cidade.objects.filter(nome=estrategia.pracas[0])
                        .values_list("pk", flat=True).first()
                    )
                try:
                    contratar_projeto_setorial(
                        grupo=grupo, rodada=rodada, usuario=ceo, setor=setor,
                        linha_id=linha, praca_id=praca,
                    )
                except ValidationError as erro:
                    # Silenciar aqui esconderia um projeto que nao entrou na
                    # turma de demonstracao -- e o professor abriria a tela
                    # esperando ver o aprimoramento que o seed prometeu.
                    self.stdout.write(f"  {grupo.nome}: {setor} nao contratado -- {erro.messages[0]}")
                grupo.refresh_from_db()

        if estrategia.treina and grupo.capital > CUSTO_TREINAMENTO:
            try:
                comprar_treinamento(grupo=grupo, rodada=rodada, usuario=ceo)
            except ValidationError:
                pass
            grupo.refresh_from_db()

        if estrategia.pesquisa and estrategia.pracas:
            cidade = Cidade.objects.filter(nome=estrategia.pracas[0]).first()
            if cidade:
                try:
                    comprar_pesquisa(grupo, rodada.pk, cidade.pk, ceo)
                except ValidationError:
                    pass
                grupo.refresh_from_db()

    def comprar_insumos(self, grupo, estrategia, rodada, produtos, composicoes):
        """Compra a MP da PROXIMA rodada (7.3), dentro do caixa e do RN-05.

        O 7.3 entrega a MP pedida na rodada N para a producao de N+1, entao a
        quantidade e a da ordem que a equipe vai mandar na rodada seguinte --
        por isso a rodada 1 so compra, e a producao comeca na 2.
        """
        from app.services.logistica import peso_produtos_remetidos

        necessidade = self.insumo_para_capacidade_cheia(
            self.capacidades(grupo, rodada.numero + 1, produtos), composicoes
        )
        reserva = Decimal(grupo.trabalhadores) * CUSTO_OPERADOR_POR_RODADA * FOLGA_FOLHA
        orcamento = grupo.jogo.config.capital_inicial * estrategia.insumos
        disponivel = min(orcamento, grupo.capital - reserva)
        bruto = sum(
            (kg * materia.preco_unitario for materia, kg in necessidade.items()),
            Decimal("0"),
        )
        # Reduz todas as MPs na MESMA proporcao. Gastar o orcamento nas mais
        # baratas deixaria a composicao do 6.1 incompleta e a producao da
        # rodada seguinte sairia zerada por falta de uma unica MP.
        escala = min(Decimal("1"), disponivel / bruto) if bruto > 0 and disponivel > 0 else Decimal("0")
        if escala <= 0:
            return

        capacidade_kg = capacidade_frete_kg(grupo, rodada.numero)
        for materia, kg in sorted(necessidade.items(), key=lambda item: item[0].codigo):
            # RN-05: o teto da rodada e 150% do consumo a plena capacidade.
            kg = min(kg * escala, limite_de_compra(grupo, materia, rodada.numero)["restante"])
            kg = Decimal(int(kg))
            if kg <= 0:
                continue
            # 7.1: a MP so vem de fornecedor cadastrado. Entre eles, o mais
            # perto -- o 7.2 cobra por km rodado.
            cidade = materia.fornecedores.order_by("distancia_km").first()
            if cidade is None:
                continue
            frete = calcular_frete_materia_prima(
                distancia_km=cidade.distancia_km,
                quantidade_kg=kg,
                peso_remetido_kg=peso_produtos_remetidos(grupo, cidade, rodada.numero),
                capacidade_kg=capacidade_kg,
            )
            total = kg * materia.preco_unitario + frete["custo"]
            if total > grupo.capital:
                continue
            CompraMateriaPrima.objects.create(
                grupo=grupo, materia_prima=materia, cidade_fornecedora=cidade,
                rodada_pedido=rodada.numero, rodada_recebimento=rodada.numero + 1,
                quantidade_kg=kg, preco_unitario=materia.preco_unitario,
                custo_logistico=frete["custo"], desconto_logistico=frete["desconto_retorno"],
                valor_total=total,
            )
            _debitar_compra(grupo, rodada.numero, total)

    def submeter(self, grupo, ceo, rodada):
        """11.2: a submissao e o ato de fechar a rodada, nao um texto."""
        decisao = Decisao.objects.create(
            grupo=grupo, rodada=rodada.numero,
            descricao=f"Decisões da rodada {rodada.numero}",
        )
        AuditoriaSubmissaoRodada.objects.create(
            grupo=grupo, rodada=rodada.numero, usuario=ceo, decisao=decisao,
            ip_origem="127.0.0.1",
        )

    # -- saida --------------------------------------------------------------

    def relatar(self, nome, config, jogo, gamemaster, equipes, atual, senha, senha_dada):
        from app.models import IndicadorRodadaGrupo

        self.stdout.write(self.style.SUCCESS(f'\nTurma "{nome}" criada.'))
        self.stdout.write(
            f"  config {config.id}: {config.numero_rodadas} rodadas, "
            "modulos infraestrutura/pessoas/eventos_estendidos/pesquisa_mercado ligados"
        )
        self.stdout.write(f"  rodadas 1 a {atual - 1} fechadas, rodada {atual} aberta")
        rodada = Rodada.objects.filter(jogo=jogo, numero=atual).first()
        if rodada:
            self.stdout.write(f"  prazo da rodada {atual}: {rodada.fim:%d/%m/%Y %H:%M}")

        self.stdout.write("\nEstrategia e situacao por equipe")
        for indice, (grupo, _, estrategia) in enumerate(equipes):
            grupo.refresh_from_db()
            score = (
                IndicadorRodadaGrupo.objects.filter(grupo=grupo, rodada=atual - 1)
                .values_list("score_multicriterio", flat=True)
                .first()
            )
            if Decisao.objects.filter(grupo=grupo, rodada=atual).exists():
                situacao = "submetida"
            elif Producao.objects.filter(grupo=grupo, rodada=atual).exists():
                situacao = "decidida, sem submeter"
            else:
                situacao = "sem decisao"
            self.stdout.write(
                f"  {grupo.nome:<18} {estrategia.rotulo:<42} "
                f"caixa R$ {grupo.capital:>14,.2f}  score R{atual - 1} "
                f"{score if score is not None else '--':>6}  "
                f"R{atual}: {situacao}"
            )

        self.stdout.write("\nContas de teste")
        cabecalho = f"  {'E-MAIL':<34} {'PERFIL':<16} {'EQUIPE':<18} SENHA"
        self.stdout.write(cabecalho)
        self.stdout.write("  " + "-" * (len(cabecalho) - 2))
        linhas = [(gamemaster, "gamemaster", "-")]
        for grupo, _, _ in equipes:
            for membro in grupo.membros.order_by("tipo_usuario", "id_usuario"):
                linhas.append((membro, membro.get_tipo_usuario_display(), grupo.nome))
        for usuario, perfil, equipe in linhas:
            self.stdout.write(
                f"  {usuario.email_usuario:<34} {perfil:<16} {equipe:<18} {senha}"
            )
        if not senha_dada:
            self.stdout.write(self.style.WARNING(
                f"\n  Senha gerada nesta execucao: {senha} (nao fica gravada em lugar nenhum)"
            ))

    # -- limpeza ------------------------------------------------------------

    def remover_turma(self, nome):
        """Apaga a turma de mesmo nome e o que pende dela, sem tocar em outra."""
        jogo = Jogo.objects.filter(nome=nome).first()
        if not jogo:
            return
        ids = list(
            User.objects.filter(grupos__jogo=jogo).distinct().values_list("pk", flat=True)
        )
        config = jogo.config
        # A turma sai PRIMEIRO: `CEOGrupoRodada.usuario` e `Treinamento
        # RodadaGrupo.contratado_por` sao PROTECT, entao apagar o aluno antes
        # da turma falha em qualquer turma que tenha rodada registrada --
        # que aqui e sempre o caso. Apagar o jogo cascateia grupos, CEOs,
        # decisoes e projetos; so entao os usuarios ficam soltos.
        jogo.delete()
        User.objects.filter(pk__in=ids).delete()
        User.objects.filter(email_usuario=f"professor@{dominio_da_turma(nome)}").delete()
        if config and not config.jogos.exists() and config.id != 1:
            config.delete()
        self.stdout.write(f'Turma "{nome}" removida ({len(ids)} usuários).')
