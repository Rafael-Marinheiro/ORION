from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.models import (
    Cidade,
    DemandaCidadeProduto,
    Distribuicao,
    Evento,
    EventoRodada,
    GameConfig,
    Grupo,
    Jogo,
    PesquisaMercado,
    Produto,
    Rodada,
    User,
)
from app.services.pesquisa_mercado import comprar_pesquisa, projetar_mercado


@override_settings(SECURE_SSL_REDIRECT=False)
class PesquisaMercadoTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.config = GameConfig.objects.create(pesquisa_mercado=True, preco_pesquisa_mercado=6500)
        cls.jogo = Jogo.objects.create(nome="Turma piloto", config=cls.config)
        cls.rodada = Rodada.objects.create(jogo=cls.jogo, numero=2, fim=timezone.now() + timedelta(hours=1))
        cls.anterior = Rodada.objects.create(jogo=cls.jogo, numero=1, fim=timezone.now(), fechada=True)
        cls.cidade = Cidade.objects.create(nome="Recife", demanda=1200, distancia_km=290)
        cls.produto = Produto.objects.create(codigo="A", nome="A", tempo_producao_min=2)
        DemandaCidadeProduto.objects.create(cidade=cls.cidade, produto=cls.produto, demanda_maxima=1000)
        cls.grupo = Grupo.objects.create(jogo=cls.jogo, nome="Equipe 1", capital=10000)
        cls.rival = Grupo.objects.create(jogo=cls.jogo, nome="Equipe 2", capital=10000)
        cls.terceira = Grupo.objects.create(jogo=cls.jogo, nome="Equipe 3", capital=10000)
        cls.ceo = User.objects.create_user(
            email_usuario="ceo@example.com", nome_usuario="CEO", tipo_usuario="lider_grupo",
            password="SenhaPesquisa42",
        )
        cls.outro_ceo = User.objects.create_user(
            email_usuario="rival@example.com", nome_usuario="Rival", tipo_usuario="lider_grupo",
            password="SenhaPesquisa42",
        )
        cls.membro = User.objects.create_user("membro@example.com", "Membro", "SenhaPesquisa42")
        cls.grupo.membros.add(cls.ceo, cls.membro)
        cls.rival.membros.add(cls.outro_ceo)

    def comprar(self):
        return self.client.post(
            reverse("pesquisa_mercado", args=[self.rodada.pk]),
            {"cidade": self.cidade.pk},
        )

    def venda(self, grupo, rodada, unidades, preco):
        Distribuicao.objects.create(
            grupo=grupo, produto=self.produto, cidade=self.cidade, rodada=rodada,
            quantidade=unidades, quantidade_vendida=unidades, preco_unitario=preco,
            custo_transporte=0, receita_realizada=unidades * preco, processada=True,
        )

    def test_compra_privada_e_reenvio_idempotente(self):
        self.client.force_login(self.ceo)
        resposta = self.comprar()
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(
            resposta.url,
            f"{reverse('decisoes_rodada')}?rodada=2&praca={self.cidade.pk}#etapa-distribuicao",
        )
        self.assertEqual(self.comprar().status_code, 302)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("3500"))
        self.assertEqual(PesquisaMercado.objects.count(), 1)
        self.assertFalse(self.grupo.decisoes.filter(rodada=2).exists())

        self.client.force_login(self.membro)
        resposta = self.client.get(reverse("decisoes_rodada"))
        self.assertContains(resposta, f'data-relatorio-praca="{self.cidade.pk}"')
        self.assertEqual(self.comprar().status_code, 403)
        self.client.force_login(self.outro_ceo)
        resposta = self.client.get(reverse("decisoes_rodada"))
        self.assertNotContains(resposta, f'data-relatorio-praca="{self.cidade.pk}"')

    def test_relatorio_fica_estavel_entre_equipes(self):
        primeira, _ = comprar_pesquisa(self.grupo, self.rodada.pk, self.cidade.pk, self.ceo)
        DemandaCidadeProduto.objects.filter(cidade=self.cidade, produto=self.produto).update(demanda_maxima=800)
        segunda, _ = comprar_pesquisa(self.rival, self.rodada.pk, self.cidade.pk, self.outro_ceo)
        self.assertEqual(primeira.relatorio, segunda.relatorio)

    def test_falha_na_gravacao_desfaz_debito(self):
        with patch("app.services.pesquisa_mercado.PesquisaMercado.objects.create", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                comprar_pesquisa(self.grupo, self.rodada.pk, self.cidade.pk, self.ceo)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("10000"))
        self.assertFalse(PesquisaMercado.objects.exists())

    def test_sem_saldo_e_fora_do_prazo(self):
        self.client.force_login(self.ceo)
        Grupo.objects.filter(pk=self.grupo.pk).update(capital=6499)
        self.assertContains(self.client.get(self.comprar().url), "Saldo insuficiente")
        Rodada.objects.filter(pk=self.rodada.pk).update(fim=timezone.now() - timedelta(seconds=1))
        self.assertContains(self.client.get(self.comprar().url), "durante a rodada ativa")
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("6499"))
        self.assertFalse(PesquisaMercado.objects.exists())

    def test_historico_exige_tres_equipes_na_mesma_rodada_fechada(self):
        self.venda(self.grupo, 1, 100, 100)
        self.venda(self.grupo, 1, 100, 200)
        self.venda(self.rival, 1, 100, 300)
        self.venda(self.terceira, 2, 100, 9000)
        self.assertIsNone(projetar_mercado(self.rodada, self.cidade)["produtos"]["A"]["historico"])

        self.venda(self.terceira, 1, 300, 400)
        self.assertEqual(
            projetar_mercado(self.rodada, self.cidade)["produtos"]["A"]["historico"],
            {"rodada": 1, "unidades_vendidas": 600, "preco_medio": "300.00"},
        )

    def test_demanda_usa_apenas_o_evento_da_praca_publicado_na_turma(self):
        evento = Evento.objects.create(
            nome="Procura menor", tipo="demanda", impacto_percentual=-10,
            frase_indicativa="Procura menor no Recife",
        )
        evento.cidades.add(self.cidade)
        EventoRodada.objects.create(jogo=self.jogo, rodada=2, evento=evento)
        outro = Evento.objects.create(nome="Fora da turma", tipo="demanda", impacto_percentual=-99)
        EventoRodada.objects.create(rodada=2, evento=outro)

        relatorio = projetar_mercado(self.rodada, self.cidade)
        self.assertEqual(list(relatorio["produtos"]), ["A", "B", "C"])
        self.assertEqual(relatorio["produtos"]["A"], {"minimo": 720, "maximo": 900, "historico": None})
        self.assertEqual(relatorio["eventos"], ["Procura menor no Recife"])
