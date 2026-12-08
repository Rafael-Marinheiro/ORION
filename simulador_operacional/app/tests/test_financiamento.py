# -*- coding: utf-8 -*-
"""Emprestimo compulsorio por caixa negativo.

REGRA NOVA, DE RAFAEL (07/12/2026), sem ratificacao do Dr. Pio. A
documentacao nao define emprestimo: o 11.3.d cita "pagamentos e recebimentos
relacionados a financiamentos" sem dizer o que sao, e o RN-09 do 5 trata
caixa negativo restringindo investimento.

O enunciado: quem fecha a rodada com caixa negativo toma um emprestimo do
tamanho do rombo. Em uma parcela sao 3,5% por rodada; cada rodada a mais de
parcelamento soma 0,1 ponto percentual, ate 5,0%.
"""

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from django.urls import reverse

from app.models import (
    ConsolidadoRodadaGrupo, Financiamento, GameConfig, Grupo, Jogo, Rodada, User,
)
from app.services.financiamento import (
    cobrar_parcelas, contratar_compulsorio, custo_total_de_juros,
    opcoes_de_parcelamento, parcelas_maximas, reparcelar, taxa_para,
)
from app.services.investimentos import caixa_negativo_consecutivo


class TaxaDeJurosTest(TestCase):
    """3,5% em uma parcela, +0,1 p.p. por rodada a mais, teto de 5,0%."""

    def test_uma_parcela_e_a_taxa_base(self):
        self.assertEqual(taxa_para(1), Decimal("0.035"))

    def test_cada_parcela_a_mais_soma_um_decimo_de_ponto(self):
        self.assertEqual(taxa_para(2), Decimal("0.036"))
        self.assertEqual(taxa_para(6), Decimal("0.040"))
        self.assertEqual(taxa_para(11), Decimal("0.045"))

    def test_o_teto_e_cinco_por_cento(self):
        self.assertEqual(taxa_para(16), Decimal("0.05"))

    def test_nao_passa_do_teto(self):
        for parcelas in (17, 30, 200):
            self.assertEqual(taxa_para(parcelas), Decimal("0.05"))

    def test_parcelamento_invalido(self):
        with self.assertRaises(ValidationError):
            taxa_para(0)

    def test_parcelar_mais_barateia_a_parcela_e_encarece_o_total(self):
        principal = Decimal("100000")
        curto = custo_total_de_juros(principal, 1)
        longo = custo_total_de_juros(principal, 8)

        self.assertGreater(longo, curto)
        opcoes = {o["parcelas"]: o for o in opcoes_de_parcelamento(self._grupo(), 1, principal)}
        self.assertLess(opcoes[8]["primeira_parcela"], opcoes[1]["primeira_parcela"])

    def _grupo(self):
        jogo = Jogo.objects.create(
            nome="Turma", config=GameConfig.objects.create(numero_rodadas=15)
        )
        return Grupo.objects.create(nome="Equipe", jogo=jogo, capital=Decimal("0"))


class ParcelamentoTest(TestCase):
    def setUp(self):
        self.jogo = Jogo.objects.create(
            nome="Turma", config=GameConfig.objects.create(numero_rodadas=15)
        )
        self.grupo = Grupo.objects.create(
            nome="Equipe", jogo=self.jogo, capital=Decimal("0")
        )

    def test_nao_parcela_alem_do_fim_do_jogo(self):
        """Divida sem cobranca seria emprestimo de graca na ultima rodada."""
        self.assertEqual(parcelas_maximas(self.grupo, 13), 3)
        self.assertEqual(parcelas_maximas(self.grupo, 15), 1)

    def test_o_teto_de_dezesseis_vale_no_comeco(self):
        self.assertEqual(parcelas_maximas(self.grupo, 1), 15)

    def test_reparcelar_troca_a_taxa(self):
        emprestimo = contratar_compulsorio(self.grupo, 2, Decimal("50000"))

        reparcelar(emprestimo, 5)

        emprestimo.refresh_from_db()
        self.assertEqual(emprestimo.parcelas, 5)
        self.assertEqual(emprestimo.taxa_rodada, Decimal("0.039"))

    def test_nao_reparcela_depois_da_primeira_cobranca(self):
        """A taxa ja entrou no resultado de uma rodada fechada."""
        emprestimo = contratar_compulsorio(self.grupo, 2, Decimal("50000"))
        cobrar_parcelas(self.grupo, 3)
        emprestimo.refresh_from_db()

        with self.assertRaises(ValidationError):
            reparcelar(emprestimo, 5)


class CompulsorioTest(TestCase):
    def setUp(self):
        self.jogo = Jogo.objects.create(
            nome="Turma", config=GameConfig.objects.create(numero_rodadas=15)
        )
        self.grupo = Grupo.objects.create(
            nome="Equipe", jogo=self.jogo, capital=Decimal("-30000")
        )

    def test_cobre_exatamente_o_rombo(self):
        contratar_compulsorio(self.grupo, 3, Decimal("30000"))

        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("0"))

    def test_nasce_na_taxa_mais_baixa(self):
        """A equipe nao escolheu tomar: nao pode cair na taxa mais cara."""
        emprestimo = contratar_compulsorio(self.grupo, 3, Decimal("30000"))

        self.assertEqual(emprestimo.parcelas, 1)
        self.assertEqual(emprestimo.taxa_rodada, Decimal("0.035"))

    def test_caixa_positivo_nao_toma_emprestimo(self):
        self.assertIsNone(contratar_compulsorio(self.grupo, 3, Decimal("0")))
        self.assertIsNone(contratar_compulsorio(self.grupo, 3, Decimal("-5")))
        self.assertFalse(Financiamento.objects.exists())

    def test_fechar_a_mesma_rodada_duas_vezes_nao_empresta_duas_vezes(self):
        primeiro = contratar_compulsorio(self.grupo, 3, Decimal("30000"))

        segundo = contratar_compulsorio(self.grupo, 3, Decimal("30000"))

        self.assertEqual(primeiro.pk, segundo.pk)
        self.assertEqual(Financiamento.objects.count(), 1)


class CobrancaTest(TestCase):
    def setUp(self):
        self.jogo = Jogo.objects.create(
            nome="Turma", config=GameConfig.objects.create(numero_rodadas=15)
        )
        self.grupo = Grupo.objects.create(
            nome="Equipe", jogo=self.jogo, capital=Decimal("0")
        )

    def test_uma_parcela_quita_e_cobra_os_juros_do_principal(self):
        contratar_compulsorio(self.grupo, 2, Decimal("10000"))

        cobranca = cobrar_parcelas(self.grupo, 3)

        self.assertEqual(cobranca["amortizacao"], Decimal("10000.00"))
        self.assertEqual(cobranca["juros"], Decimal("350.00"))
        self.assertTrue(Financiamento.objects.get().quitado)

    def test_a_cobranca_nao_mexe_no_caixa(self):
        """Quem debita e o fechamento, somando a parcela aos custos."""
        contratar_compulsorio(self.grupo, 2, Decimal("10000"))
        self.grupo.refresh_from_db()
        antes = self.grupo.capital

        cobrar_parcelas(self.grupo, 3)

        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, antes)

    def test_juros_caem_junto_com_o_saldo_devedor(self):
        emprestimo = contratar_compulsorio(self.grupo, 1, Decimal("10000"))
        reparcelar(emprestimo, 4)

        primeira = cobrar_parcelas(self.grupo, 2)
        segunda = cobrar_parcelas(self.grupo, 3)

        # 4 parcelas -> 3,8%. Primeira sobre 10.000; segunda sobre 7.500.
        self.assertEqual(primeira["juros"], Decimal("380.00"))
        self.assertEqual(segunda["juros"], Decimal("285.00"))
        self.assertLess(segunda["juros"], primeira["juros"])

    def test_quita_ao_fim_das_parcelas_sem_sobra(self):
        emprestimo = contratar_compulsorio(self.grupo, 1, Decimal("10000"))
        reparcelar(emprestimo, 3)

        for rodada in (2, 3, 4):
            cobrar_parcelas(self.grupo, rodada)

        emprestimo.refresh_from_db()
        self.assertTrue(emprestimo.quitado)
        self.assertEqual(emprestimo.saldo_devedor, Decimal("0"))
        self.assertEqual(emprestimo.rodada_quitacao, 4)

    def test_nao_cobra_na_rodada_em_que_foi_contratado(self):
        """O emprestimo nasce no fechamento; cobrar ali seria no mesmo ato."""
        contratar_compulsorio(self.grupo, 3, Decimal("10000"))

        self.assertEqual(cobrar_parcelas(self.grupo, 3)["total"], Decimal("0"))


@override_settings(MIGRATION_MODULES={"app": None}, SECURE_SSL_REDIRECT=False)
class RN09ContinuaValendoTest(TestCase):
    """O emprestimo zera o saldo. O RN-09 nao pode sumir por causa disso.

    RN-09 do 5: "saldo negativo (fluxo de caixa negativo) por duas rodadas
    consecutivas implica na restricao de investimento". Com o emprestimo
    cobrindo o rombo, `saldo_caixa` fecha em zero -- olhar so o saldo faria a
    restricao nunca mais disparar.
    """

    def setUp(self):
        self.jogo = Jogo.objects.create(
            nome="Turma", config=GameConfig.objects.create(numero_rodadas=15)
        )
        self.grupo = Grupo.objects.create(
            nome="Equipe", jogo=self.jogo, capital=Decimal("0")
        )

    def _consolidado(self, rodada, saldo):
        ConsolidadoRodadaGrupo.objects.create(
            grupo=self.grupo, rodada=rodada, saldo_caixa=Decimal(saldo)
        )

    def test_rodada_socorrida_conta_como_negativa(self):
        self._consolidado(1, "0")
        self._consolidado(2, "0")
        Financiamento.objects.create(
            grupo=self.grupo, rodada_contratacao=1, valor_principal=Decimal("100"),
            parcelas=1, taxa_rodada=Decimal("0.035"), saldo_devedor=Decimal("100"),
        )
        Financiamento.objects.create(
            grupo=self.grupo, rodada_contratacao=2, valor_principal=Decimal("100"),
            parcelas=1, taxa_rodada=Decimal("0.035"), saldo_devedor=Decimal("100"),
        )

        self.assertEqual(caixa_negativo_consecutivo(self.grupo), 2)

    def test_rodada_com_caixa_folgado_zera_a_contagem(self):
        self._consolidado(1, "50000")
        self._consolidado(2, "50000")

        self.assertEqual(caixa_negativo_consecutivo(self.grupo), 0)


@override_settings(MIGRATION_MODULES={"app": None}, SECURE_SSL_REDIRECT=False)
class FechamentoTomaEmprestimoTest(TestCase):
    """A ponta a ponta: a rodada fecha no vermelho e o emprestimo aparece."""

    def setUp(self):
        call_command("seed_dados_base")
        self.jogo = Jogo.objects.create(
            nome="Turma A", config=GameConfig.objects.create(numero_rodadas=15)
        )
        # Capital que nao cobre a folha de 80 operadores: a rodada fecha
        # negativa sem a equipe precisar fazer nada.
        self.grupo = Grupo.objects.create(
            nome="Equipe Quebrada", jogo=self.jogo, capital=Decimal("1000"),
            maquinas=40, maquinas_a=15, maquinas_b=15, maquinas_c=10,
            trabalhadores=80,
        )

    def _fechar(self, numero):
        Rodada.objects.create(
            jogo=self.jogo, numero=numero,
            fim=timezone.now() - timedelta(seconds=1),
        )
        call_command("fechar_rodadas")

    def test_o_fechamento_cobre_o_rombo_e_o_caixa_nao_fica_negativo(self):
        self._fechar(1)

        self.grupo.refresh_from_db()
        emprestimo = Financiamento.objects.get(grupo=self.grupo)
        self.assertEqual(self.grupo.capital, Decimal("0"))
        self.assertGreater(emprestimo.valor_principal, 0)
        self.assertEqual(emprestimo.parcelas, 1)

    def test_a_parcela_da_rodada_seguinte_entra_nos_custos(self):
        self._fechar(1)
        emprestimo = Financiamento.objects.get(grupo=self.grupo)
        juros_esperados = emprestimo.juros_da_proxima

        self._fechar(2)

        emprestimo.refresh_from_db()
        self.assertTrue(emprestimo.quitado)
        self.assertEqual(emprestimo.juros_pagos, juros_esperados)


class TelaDeFinanciamentoTest(TestCase):
    """A tela que a equipe usa: posicao, parcelamento e contratos."""

    def setUp(self):
        self.jogo = Jogo.objects.create(
            nome="Turma B", config=GameConfig.objects.create(numero_rodadas=15)
        )
        self.grupo = Grupo.objects.create(
            nome="Equipe Endividada", jogo=self.jogo, capital=Decimal("0"),
        )
        self.ceo = User.objects.create_user(
            "endividada@turma.test", "CEO", "senha-de-teste",
            tipo_usuario="lider_grupo",
        )
        self.grupo.membros.add(self.ceo)
        self.client.force_login(self.ceo)
        self.rodada = Rodada.objects.create(
            jogo=self.jogo, numero=2, fim=timezone.now() + timedelta(hours=1),
        )
        self.emprestimo = contratar_compulsorio(self.grupo, 1, Decimal("100000"))

    def test_a_tela_abre_com_a_posicao_e_as_opcoes(self):
        resposta = self.client.get(reverse("financiamento"), secure=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Financiamento")
        # A posicao: divida, proxima cobranca e juros ja pagos.
        self.assertContains(resposta, "100.000,00")
        # O parcelamento mostra rodadas, taxa e total de juros lado a lado,
        # para a equipe comparar sem calculadora -- e sem conselho na tela.
        # A taxa e o total de juros de cada parcelamento na mesma tabela: e
        # o trade-off inteiro em uma tela, sem conselho e sem calculadora.
        self.assertContains(resposta, "3,5%")
        self.assertContains(resposta, "4,9%")
        self.assertEqual(resposta.context["divida_total"], Decimal("100000"))
        self.assertEqual(len(resposta.context["financiamentos_ativos"]), 1)
        opcoes = resposta.context["reparcelaveis"][0]["opcoes"]
        # O parcelamento para nas rodadas que restam: 15 do jogo menos a 1
        # em que o emprestimo nasceu nao e limite de taxa, e de calendario.
        self.assertEqual([o["parcelas"] for o in opcoes], list(range(1, 16)))
        self.assertEqual(opcoes[0]["custo_total_juros"], Decimal("3500.00"))
        self.assertLess(opcoes[0]["custo_total_juros"], opcoes[-1]["custo_total_juros"])
        self.assertGreater(opcoes[0]["primeira_parcela"], opcoes[-1]["primeira_parcela"])

    def test_a_equipe_reparcela_pela_tela(self):
        resposta = self.client.post(
            reverse("financiamento"),
            {"financiamento": self.emprestimo.pk, "parcelas": 4},
            secure=True,
        )
        self.assertEqual(resposta.status_code, 302)
        self.emprestimo.refresh_from_db()
        self.assertEqual(self.emprestimo.parcelas, 4)
        self.assertEqual(self.emprestimo.taxa_rodada, taxa_para(4))

    def test_quem_nao_e_o_ceo_nao_reparcela(self):
        membro = User.objects.create_user(
            "membro@turma.test", "Membro", "senha-de-teste",
            tipo_usuario="membro_grupo",
        )
        self.grupo.membros.add(membro)
        self.client.force_login(membro)
        resposta = self.client.post(
            reverse("financiamento"),
            {"financiamento": self.emprestimo.pk, "parcelas": 4},
            secure=True,
        )
        self.emprestimo.refresh_from_db()
        self.assertEqual(self.emprestimo.parcelas, 1)
        self.assertIn(resposta.status_code, (302, 403))
