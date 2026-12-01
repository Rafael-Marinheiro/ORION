"""Ensaio HTTP do piloto com cinco equipes, cinco rodadas e fechamento real."""

from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.models import (
    Cidade,
    CompraMateriaPrima,
    ConsolidadoRodadaGrupo,
    Decisao,
    DemandaCidadeProduto,
    Distribuicao,
    Evento,
    GameConfig,
    Grupo,
    InfraestruturaArmazenagemGrupo,
    Jogo,
    PesquisaMercado,
    Producao,
    Produto,
    Rodada,
    SatisfacaoRodadaGrupo,
    TreinamentoRodadaGrupo,
    User,
)


class PilotoTurmaTest(TestCase):
    senha = "SenhaPiloto42"
    nomes = ("Vega", "Rigel", "Sirius", "Altair", "Deneb")
    precos = (2500, 3000, 3500, 3800, 4700)
    vendas = (50, 30, 20, 10, 5)
    pesquisas = {(1, 0), (3, 0), (3, 3)}
    treinamentos = {(1, 1), (3, 3), (4, 1)}

    def postar(self, rota, dados=None, status=302, **kwargs):
        resposta = self.client.post(reverse(rota, kwargs=kwargs), dados or {})
        self.assertEqual(resposta.status_code, status)
        return resposta

    def configurar_turma(self):
        call_command("seed_dados_base", stdout=StringIO())
        self.professor = User.objects.create_user(
            "prof@piloto.edu", "Professor", self.senha, tipo_usuario="gamemaster"
        )
        self.client.force_login(self.professor)
        self.postar("game_config", {
            "capital_inicial": "2000000",
            "estoque_inicial": 0,
            "maquinas_iniciais": 40,
            "maquinas_iniciais_a": 15,
            "maquinas_iniciais_b": 15,
            "maquinas_iniciais_c": 10,
            "trabalhadores_iniciais": 80,
            "numero_rodadas": 5,
            "produtos_habilitados": "A,B,C",
            "modulo_producao": "on",
            "modulo_distribuicao": "on",
            "modulo_financeiro": "on",
            "pesquisa_mercado": "on",
            "preco_pesquisa_mercado": "6500",
            "pessoas": "on",
            "infraestrutura": "on",
            "peso_eo": "0",
            "peso_df": "0",
            "peso_ee": "0",
            "peso_sd": "1",
            "peso_ds": "0",
        })
        self.jogo = Jogo.objects.get(nome="Jogo Principal")
        self.assertTrue(self.jogo.config.pesquisa_mercado)
        self.assertTrue(self.jogo.config.pessoas)
        self.assertTrue(self.jogo.config.infraestrutura)
        self.assertEqual(self.jogo.config.preco_pesquisa_mercado, Decimal("6500"))
        self.equipes = []
        for nome in self.nomes:
            cadastro = {
                "nome": nome, "jogo": self.jogo.pk, "form-TOTAL_FORMS": 3,
                "form-INITIAL_FORMS": 0, "form-0-lider": "on",
            }
            for indice in range(3):
                cadastro.update({
                    f"form-{indice}-nome": f"{nome} {indice}",
                    f"form-{indice}-email": f"{nome.lower()}{indice}@piloto.edu",
                    f"form-{indice}-senha": self.senha,
                })
            self.postar("criar_grupo", cadastro)
            self.equipes.append(Grupo.objects.get(jogo=self.jogo, nome=nome))

        outro_jogo = Jogo.objects.create(nome="Turma externa", config=GameConfig.objects.create())
        self.externo = User.objects.create_user(
            "externo@piloto.edu", "Externo", self.senha, tipo_usuario="lider_grupo"
        )
        rival = Grupo.objects.create(
            nome="Equipe externa", jogo=outro_jogo, lider=self.externo, capital=999
        )
        rival.membros.add(self.externo)
        self.rival = rival
        self.produto = Produto.objects.get(codigo="A")
        self.praca = Cidade.objects.get(nome="Recife")
        # Cinco lotes iguais disputam uma procura pequena. As cinco faixas
        # de preço vendem quantidades inteiras e nenhuma esgota a oferta.
        DemandaCidadeProduto.objects.filter(cidade=self.praca, produto=self.produto).update(
            demanda_maxima=115
        )
        self.receita = list(self.produto.composicoes.select_related("materia_prima"))
        nomes_fornecedores = ("Fortaleza", "Recife", "Aracaju", "João Pessoa")
        cidades = {
            cidade.nome: cidade for cidade in Cidade.objects.filter(nome__in=nomes_fornecedores)
        }
        self.fornecedores = dict(zip(("MP1", "MP2", "MP3", "MP4"), (
            cidades[nome] for nome in nomes_fornecedores
        )))

    def abrir(self, numero):
        self.client.force_login(self.professor)
        self.postar("abrir_rodada", {
            "jogo": self.jogo.pk,
            "numero": numero,
            "fim": timezone.now() + timedelta(hours=1),
        })
        return Rodada.objects.get(jogo=self.jogo, numero=numero)

    def adquirir(self, rodada, grupo, indice):
        numero = rodada.numero
        if (numero, indice) in self.pesquisas:
            saldo = Grupo.objects.get(pk=grupo.pk).capital
            for _ in range(2):
                self.postar("pesquisa_mercado", {"cidade": self.praca.pk}, rodada_pk=rodada.pk)
            grupo.refresh_from_db()
            self.assertEqual(grupo.capital, saldo - Decimal("6500"))
            self.assertFalse(Decisao.objects.filter(grupo=grupo, rodada=numero).exists())
        if (numero, indice) in self.treinamentos:
            self.postar("contratar_treinamento", rodada_pk=rodada.pk)
        if (numero, indice) == (1, 2):
            self.postar("contratar_infraestrutura", rodada_pk=rodada.pk)

    def operar(self, rodada, grupo, indice):
        numero = rodada.numero
        producao = 120 if indice == 2 else 100
        if numero == 1:
            for item in self.receita:
                materia = item.materia_prima
                self.postar("decisoes_rodada", {
                    "enviar_compra_mp": "1",
                    "materia_prima": materia.pk,
                    "cidade_fornecedora": self.fornecedores[materia.codigo].pk,
                    "quantidade_kg": item.quantidade_por_unidade * producao * 4,
                })
            compras = CompraMateriaPrima.objects.filter(grupo=grupo, rodada_pedido=1)
            self.assertEqual(compras.count(), 4)
            self.assertEqual(
                set(compras.values_list("rodada_recebimento", "recebida")), {(2, False)}
            )
        else:
            if numero == 2:
                self.assertFalse(CompraMateriaPrima.objects.filter(grupo=grupo, recebida=False).exists())
            self.postar("decisoes_rodada", {
                "enviar_producao": "1", "produto": self.produto.pk,
                "quantidade_planejada": producao,
            })
            self.postar("decisoes_rodada", {
                "enviar_envio": "1", "produto": self.produto.pk, "cidade": self.praca.pk,
                "quantidade": 100, "preco_unitario": self.precos[indice],
            })
            envio = Distribuicao.objects.get(grupo=grupo, rodada=numero, estoque_local=False)
            self.assertFalse(envio.processada)
            self.assertEqual(envio.quantidade_vendida, 0)
        self.postar("decisoes_rodada", {"enviar_decisao": "1"})
        self.assertTrue(Decisao.objects.filter(grupo=grupo, rodada=numero).exists())

    def conferir_sigilo(self, rodada):
        vega, rigel = self.equipes[:2]
        membro = vega.membros.exclude(pk=vega.lider_id).first()
        self.client.force_login(membro)
        rota = reverse("decisoes_rodada")
        resposta = self.client.get(rota)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual([p.grupo_id for p in resposta.context["pesquisas_rodada"]], [vega.pk])
        self.assertFalse(resposta.context["pesquisa_pode_comprar"])
        self.postar("pesquisa_mercado", {"cidade": self.praca.pk}, 403, rodada_pk=rodada.pk)

        self.client.force_login(rigel.lider)
        self.assertEqual(self.client.get(rota).context["pesquisas_rodada"], [])
        self.client.force_login(self.externo)
        self.postar("pesquisa_mercado", {"cidade": self.praca.pk}, 404, rodada_pk=rodada.pk)
        self.postar("contratar_treinamento", status=404, rodada_pk=rodada.pk)
        self.postar("contratar_infraestrutura", status=404, rodada_pk=rodada.pk)

    def conferir_fechamento(self, rodada):
        numero = rodada.numero
        for indice, grupo in enumerate(self.equipes):
            resumo = ConsolidadoRodadaGrupo.objects.get(grupo=grupo, rodada=numero)
            ofertas = Distribuicao.objects.filter(grupo=grupo, rodada=numero)
            vendidas = sum(ofertas.values_list("quantidade_vendida", flat=True))
            if numero <= 2:
                self.assertEqual(vendidas, self.vendas[indice] if numero == 2 else 0)
            if numero > 1:
                saldos = Distribuicao.objects.filter(
                    grupo=grupo, rodada=numero + 1, estoque_local=True
                )
                self.assertEqual(
                    sum(saldos.values_list("quantidade", flat=True)),
                    sum(ofertas.values_list("quantidade", flat=True)) - vendidas,
                )
            self.assertEqual(resumo.total_vendido, vendidas)
            self.assertEqual(resumo.receita_vendas, Decimal(vendidas * self.precos[indice]))
            self.assertEqual(resumo.score_multicriterio, resumo.sd_percent)
            self.assertEqual(resumo.penalidade_sem_submissao, 0)
            self.assertEqual(
                resumo.custo_pesquisa_mercado,
                Decimal("6500") if (numero, indice) in self.pesquisas else 0,
            )
            self.assertEqual(
                resumo.custo_treinamento,
                Decimal("12000") if (numero, indice) in self.treinamentos else 0,
            )
            self.assertEqual(
                resumo.custo_aquisicao_armazenagem, Decimal("24000") if (numero, indice) == (1, 2) else 0
            )
            self.assertEqual(
                resumo.custo_manutencao_armazenagem, Decimal("1000") if indice == 2 and numero > 1 else 0
            )
            self.assertEqual(
                resumo.economia_armazenagem, Decimal("135.60") * (numero - 1) if indice == 2 else 0
            )
            if numero > 1:
                ordem = Producao.objects.get(grupo=grupo, rodada=numero)
                self.assertEqual(ordem.quantidade_produzida, 120 if indice == 2 else 100)
                anterior = ConsolidadoRodadaGrupo.objects.get(grupo=grupo, rodada=numero - 1)
                self.assertEqual(
                    resumo.saldo_caixa,
                    anterior.saldo_caixa + resumo.receita_vendas - resumo.custos_totais,
                )

    def conferir_relatorio_e_classificacao(self):
        vega, rigel, sirius, _, deneb = self.equipes
        for grupo, numero, linhas_esperadas in (
            (vega, 3, {"Pesquisa de mercado": Decimal("-6500")}),
            (rigel, 4, {"Treinamento de funcionários": Decimal("-12000")}),
            (sirius, 1, {"Aquisição de armazenagem eficiente": Decimal("-24000")}),
            (sirius, 5, {
                "Manutenção de armazenagem eficiente": Decimal("-1000"),
                "Economia de armazenagem de A e C": Decimal("542.40"),
            }),
        ):
            self.client.force_login(grupo.lider)
            resposta = self.client.get(reverse("relatorios"), {"rodada": numero})
            self.assertEqual(resposta.status_code, 200)
            dre = resposta.context["dre_linhas"]
            linhas = {linha["rotulo"]: linha["valor"] for linha in dre}
            for rotulo, valor in linhas_esperadas.items():
                self.assertEqual(linhas[rotulo], valor)
            self.assertEqual(sum(linha["valor"] for linha in dre[:-1]), dre[-1]["valor"])

        self.client.force_login(deneb.lider)
        resposta = self.client.get(reverse("classificacao_final"))
        self.assertEqual(resposta.status_code, 200)
        tabela = resposta.context["grupos"]
        self.assertEqual([linha["grupo"].pk for linha in tabela], [g.pk for g in self.equipes])
        self.assertEqual([linha["pontuacao"] for linha in tabela], sorted(
            (linha["pontuacao"] for linha in tabela), reverse=True
        ))

    def test_cinco_equipes_operam_e_publicam_cinco_rodadas(self):
        self.configurar_turma()
        estabilidade = Evento.objects.get(nome="Estabilidade econômica")
        with (
            patch("app.services.eventos.random.choice", return_value=estabilidade),
            patch("app.services.eventos.CHANCE_EVENTO_DUPLO", 0),
        ):
            for numero in range(1, 6):
                with self.subTest(rodada=numero):
                    rodada = self.abrir(numero)
                    for indice, grupo in enumerate(self.equipes):
                        self.client.force_login(grupo.lider)
                        self.adquirir(rodada, grupo, indice)
                        self.operar(rodada, grupo, indice)
                    if numero == 1:
                        self.conferir_sigilo(rodada)

                    self.client.force_login(self.professor)
                    consulta = {"jogo": self.jogo.pk, "rodada": numero}
                    aberto = self.client.get(reverse("gerenciamento_jogo"), consulta).context["analise_piloto"]
                    self.assertNotIn(numero, [r.numero for r in aberto["rodadas"]])
                    Rodada.objects.filter(pk=rodada.pk).update(fim=timezone.now() - timedelta(seconds=1))
                    call_command("fechar_rodadas", stdout=StringIO())
                    rodada.refresh_from_db()
                    self.assertTrue(rodada.fechada)
                    self.conferir_fechamento(rodada)

                    publicado = self.client.get(
                        reverse("gerenciamento_jogo"), consulta
                    ).context["analise_piloto"]
                    self.assertEqual(publicado["rodada"], rodada)
                    self.assertEqual(publicado["total_pesquisas"], {1: 1, 3: 2}.get(numero, 0))
                    praca = next(p for p in publicado["pracas"] if p["id"] == self.praca.pk)
                    self.assertEqual(praca["quantidade_vendida"], 115 if numero > 1 else 0)
                    self.assertEqual(praca["quantidade_pesquisas"], publicado["total_pesquisas"])
                    self.assertEqual(len(publicado["equipes"]), 5)
                    if numero == 3:
                        vega, altair = (self.equipes[i] for i in (0, 3))
                        pesquisas = PesquisaMercado.objects.filter(rodada=rodada)
                        relatorio = pesquisas.get(grupo=vega).relatorio
                        self.assertEqual(pesquisas.get(grupo=altair).relatorio, relatorio)
                        self.assertEqual(relatorio["produtos"]["A"]["historico"], {
                            "rodada": 2, "unidades_vendidas": 115, "preco_medio": "3013.04",
                        })
                        self.assertIsNone(relatorio["produtos"]["B"]["historico"])

        self.assertEqual(ConsolidadoRodadaGrupo.objects.filter(grupo__jogo=self.jogo).count(), 25)
        self.assertEqual(PesquisaMercado.objects.count(), 3)
        self.assertEqual(TreinamentoRodadaGrupo.objects.count(), 3)
        projeto = InfraestruturaArmazenagemGrupo.objects.get(grupo=self.equipes[2])
        self.assertEqual(projeto.rodada_ativacao, 2)
        historia = SatisfacaoRodadaGrupo.objects.filter(grupo=self.equipes[1]).order_by("rodada")
        self.assertEqual(list(historia.values_list("indice_final", flat=True)), [77, 77, 77, 82, 82])
        self.rival.refresh_from_db()
        self.assertEqual(self.rival.capital, 999)
        self.conferir_relatorio_e_classificacao()
