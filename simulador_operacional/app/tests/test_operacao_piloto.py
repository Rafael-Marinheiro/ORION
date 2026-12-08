from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.modelos_operacao import (
    Financiamento,
    InfraestruturaArmazenagemGrupo,
    SatisfacaoRodadaGrupo,
    TreinamentoRodadaGrupo,
)
from app.models import (
    CapacidadeProdutoGrupo,
    Cidade,
    CompraMateriaPrima,
    ComposicaoProduto,
    ConsolidadoRodadaGrupo,
    Decisao,
    Distribuicao,
    EstoqueMateriaPrima,
    EstoqueProduto,
    GameConfig,
    Grupo,
    Jogo,
    MateriaPrima,
    Producao,
    Produto,
    ResultadoFinanceiro,
    Rodada,
    User,
)
from app.services.dre import conferir_dre
from app.services.operacao_piloto import (
    capacidade_linha_na_rodada,
    comprar_treinamento,
    contexto_operacao,
    contratar_armazenagem,
    fator_capacidade_satisfacao,
    pontos_por_carga,
)


class OperacaoPilotoTest(TestCase):
    def setUp(self):
        self.config = GameConfig.objects.create(pessoas=True, infraestrutura=True)
        self.jogo = Jogo.objects.create(nome="Piloto", config=self.config)
        self.grupo = Grupo.objects.create(nome="Vega", jogo=self.jogo, capital=100000)
        self.ceo = User.objects.create_user(
            email_usuario="piloto@teste.com", nome_usuario="CEO", password="senha-teste",
            tipo_usuario="lider_grupo"
        )
        self.grupo.membros.add(self.ceo)
        self.rodada = self.abrir_rodada(1)

    def abrir_rodada(self, numero):
        return Rodada.objects.create(
            jogo=self.jogo,
            numero=numero,
            fim=timezone.now() + timedelta(hours=1),
            sorteio_evento=False,
        )

    def submeter(self, rodada):
        Decisao.objects.create(grupo=self.grupo, rodada=rodada.numero, descricao="Submissão")

    def fechar(self, rodada):
        rodada.fim = timezone.now() - timedelta(seconds=1)
        rodada.save(update_fields=["fim"])
        call_command("fechar_rodadas", stdout=StringIO())
        rodada.refresh_from_db()
        return ConsolidadoRodadaGrupo.objects.get(grupo=self.grupo, rodada=rodada.numero)

    def test_projetos_setoriais_debitam_separadamente_e_mudam_a_fabrica_em_d_mais_um(self):
        self.grupo.capital = Decimal("200000")
        self.grupo.save(update_fields=["capital"])
        self.client.force_login(self.ceo)
        for setor in ("frete", "producao"):
            rota = reverse("contratar_projeto_setorial", args=[self.rodada.pk, setor])
            for _ in range(2):
                self.assertEqual(self.client.post(rota, secure=True).status_code, 302)
        self.assertEqual(self.client.post(
            reverse("contratar_infraestrutura", args=[self.rodada.pk]), secure=True
        ).status_code, 302)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, 68000)

        produto = Produto.objects.create(codigo="A", nome="Atlas", tempo_producao_min=10)
        mp = MateriaPrima.objects.create(codigo="MP1", nome="MP1", preco_unitario=1)
        ComposicaoProduto.objects.create(
            produto=produto, materia_prima=mp, quantidade_por_unidade=1000
        )
        linha = CapacidadeProdutoGrupo.objects.create(
            grupo=self.grupo, produto=produto, maquinas=2, operadores=4, minutos_por_maquina=400
        )
        EstoqueProduto.objects.create(
            grupo=self.grupo, produto=produto, rodada_entrada=1, quantidade=400
        )
        self.assertEqual(capacidade_linha_na_rodada(linha, 1), 80)
        self.submeter(self.rodada)
        primeira = self.fechar(self.rodada)
        self.assertEqual(primeira.custo_aquisicao_armazenagem, 24000)
        self.assertEqual(primeira.custo_ampliacao_frete, 48000)
        self.assertEqual(primeira.custo_automacao_producao, 60000)
        self.assertEqual(primeira.penalidade_sem_submissao, 0)
        self.assertEqual(conferir_dre(primeira), 0)

        segunda = self.abrir_rodada(2)
        self.assertEqual(capacidade_linha_na_rodada(linha, 2), 92)
        painel = self.client.get(reverse("painel_grupo"), secure=True)
        self.assertContains(painel, "Frota ampliada")
        self.assertContains(painel, "Armazém ampliado")
        self.assertContains(painel, "Linhas automatizadas")
        self.assertEqual(painel.context["infraestrutura_fabrica"]["frete"]["capacidade"], 18000)
        self.assertEqual(painel.context["infraestrutura_fabrica"]["armazenagem"]["capacidade"], 360000)
        self.assertEqual(painel.context["infraestrutura_fabrica"]["armazenagem"]["ocupado"], 360000)
        self.assertEqual(painel.context["infraestrutura_fabrica"]["armazenagem"]["excedente"], 40000)
        decisao = self.client.get(reverse("decisoes_rodada"), secure=True)
        self.assertEqual(decisao.context["planejamento_compra"]["capacidade_caminhao"], 18000)
        self.assertEqual(decisao.context["guia_distribuicao"]["caminhao_kg"], 18000)

        cidade = Cidade.objects.create(nome="Fortaleza", distancia_km=527, demanda=100)
        EstoqueMateriaPrima.objects.create(grupo=self.grupo, materia_prima=mp, quantidade_kg=100000)
        rota = reverse("decisoes_rodada")
        self.client.post(rota, {
            "enviar_producao": "1", "produto": produto.pk, "quantidade_planejada": 92,
        }, secure=True)
        self.client.post(rota, {
            "enviar_envio": "1", "produto": produto.pk, "cidade": cidade.pk,
            "quantidade": 13, "preco_unitario": 2000,
        }, secure=True)
        self.client.post(rota, {
            "enviar_compra_mp": "1", "materia_prima": mp.pk, "cidade_fornecedora": cidade.pk,
            "quantidade_kg": 13000,
        }, secure=True)
        compra = CompraMateriaPrima.objects.get(grupo=self.grupo, rodada_pedido=2)
        self.assertEqual(compra.custo_logistico, Decimal("527.00"))
        self.submeter(segunda)
        fechamento = self.fechar(segunda)
        envio = Distribuicao.objects.get(grupo=self.grupo, rodada=2)
        self.assertEqual(envio.custo_transporte, Decimal("3135.00"))
        ordem = Producao.objects.get(grupo=self.grupo, rodada=2)
        self.assertEqual(ordem.quantidade_produzida, 92)
        self.assertEqual(fechamento.custo_ampliacao_frete, 0)
        self.assertEqual(fechamento.custo_automacao_producao, 0)
        self.assertEqual(fechamento.economia_armazenagem, Decimal("1080.00"))
        self.assertEqual(conferir_dre(fechamento), 0)

    def test_proibicoes_isolam_turmas_ceo_submissao_e_caixa(self):
        outro = User.objects.create_user(
            email_usuario="membro@teste.com", nome_usuario="Membro", password="senha-teste"
        )
        self.grupo.membros.add(outro)
        with self.assertRaisesMessage(ValidationError, "Apenas o CEO"):
            comprar_treinamento(grupo=self.grupo, rodada=self.rodada, usuario=outro)

        outra_config = GameConfig.objects.create()
        outra_turma = Jogo.objects.create(nome="Controle", config=outra_config)
        outra_rodada = Rodada.objects.create(
            jogo=outra_turma, numero=1, fim=self.rodada.fim, sorteio_evento=False
        )
        with self.assertRaisesMessage(ValidationError, "não pertence"):
            comprar_treinamento(grupo=self.grupo, rodada=outra_rodada, usuario=self.ceo)

        self.config.pessoas = False
        self.config.save(update_fields=["pessoas"])
        with self.assertRaisesMessage(ValidationError, "desativado"):
            comprar_treinamento(grupo=self.grupo, rodada=self.rodada, usuario=self.ceo)

        self.grupo.capital = Decimal("23999.99")
        self.grupo.save(update_fields=["capital"])
        with self.assertRaisesMessage(ValidationError, "Saldo insuficiente"):
            contratar_armazenagem(grupo=self.grupo, rodada=self.rodada, usuario=self.ceo)

        self.submeter(self.rodada)
        with self.assertRaisesMessage(ValidationError, "já foi enviada"):
            contratar_armazenagem(grupo=self.grupo, rodada=self.rodada, usuario=self.ceo)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("23999.99"))
        self.assertFalse(ResultadoFinanceiro.objects.filter(grupo=self.grupo).exists())
        self.assertFalse(TreinamentoRodadaGrupo.objects.exists())
        self.assertFalse(InfraestruturaArmazenagemGrupo.objects.exists())

    def test_treinamento_sem_operacao_e_aquisicao_ativam_com_debitos_unicos(self):
        mp = MateriaPrima.objects.create(codigo="MP1", nome="MP1", preco_unitario=20)
        for codigo in ("A", "B", "C"):
            produto = Produto.objects.create(
                codigo=codigo, nome=codigo, perecivel=codigo == "B", validade_rodadas=1
            )
            ComposicaoProduto.objects.create(produto=produto, materia_prima=mp, quantidade_por_unidade=1)
            EstoqueProduto.objects.create(
                grupo=self.grupo, produto=produto, rodada_entrada=1, quantidade=100
            )

        for contratar in (comprar_treinamento, contratar_armazenagem):
            contratar(grupo=self.grupo, rodada=self.rodada, usuario=self.ceo)
            with self.assertRaises(ValidationError):
                contratar(grupo=self.grupo, rodada=self.rodada, usuario=self.ceo)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("64000"))
        contexto = contexto_operacao(grupo=self.grupo, rodada=self.rodada)
        self.assertTrue(contexto["prazo_armazenagem_insuficiente"])
        self.assertFalse(contexto["armazenagem_ativa"])
        self.assertEqual(contexto["projecao_satisfacao"]["indice_final"], 77)

        self.submeter(self.rodada)
        primeira = self.fechar(self.rodada)
        self.assertEqual(primeira.penalidade_sem_submissao, 0)
        self.assertEqual(primeira.custo_treinamento, 12000)
        self.assertEqual(primeira.custo_aquisicao_armazenagem, 24000)
        self.assertEqual(primeira.economia_armazenagem, 0)
        self.assertEqual(primeira.custo_manutencao_armazenagem, 0)
        self.assertEqual(primeira.custos_operacionais, 0)
        self.assertEqual(conferir_dre(primeira), 0)
        satisfacao = SatisfacaoRodadaGrupo.objects.get(grupo=self.grupo, rodada=1)
        self.assertEqual((satisfacao.carga, satisfacao.indice_final), (0, 77))
        lote_b = EstoqueProduto.objects.get(grupo=self.grupo, produto__codigo="B")
        self.assertEqual(lote_b.quantidade, 0)
        historico = contexto_operacao(grupo=self.grupo, rodada=self.rodada)
        self.assertEqual(historico["satisfacao_atual"], 77)
        self.assertIsNone(historico["projecao_satisfacao"])

        rodada_2 = self.abrir_rodada(2)
        with self.assertRaisesMessage(ValidationError, "já contratou"):
            contratar_armazenagem(grupo=self.grupo, rodada=rodada_2, usuario=self.ceo)
        self.assertTrue(contexto_operacao(grupo=self.grupo, rodada=rodada_2)["armazenagem_ativa"])
        segunda = self.fechar(rodada_2)
        self.assertEqual(segunda.custo_treinamento, 0)
        self.assertEqual(segunda.custo_aquisicao_armazenagem, 0)
        self.assertEqual(segunda.custo_manutencao_armazenagem, 1000)
        self.assertEqual(segunda.economia_armazenagem, 12)
        self.assertEqual(conferir_dre(segunda), 0)
        # O caixa fecharia negativo; o emprestimo compulsorio o zera e o
        # rombo passa a ser divida. Ver docs/REGRAS_11-2_E_RODADAS.md.
        rombo = -(primeira.saldo_caixa - segunda.custos_totais)
        self.assertEqual(segunda.saldo_caixa, 0)
        self.assertEqual(
            Financiamento.objects.get(grupo=self.grupo, rodada_contratacao=2).valor_principal,
            rombo,
        )

        call_command("fechar_rodadas", stdout=StringIO())
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, segunda.saldo_caixa)
        self.assertEqual(self.grupo.satisfacao_funcionarios.count(), 2)

    def test_indice_anterior_reduz_minutos_apos_afastamento(self):
        produto = Produto.objects.create(codigo="A", nome="A", tempo_producao_min=1)
        mp = MateriaPrima.objects.create(codigo="MP1", nome="MP1", preco_unitario=1)
        ComposicaoProduto.objects.create(produto=produto, materia_prima=mp, quantidade_por_unidade=1)
        EstoqueMateriaPrima.objects.create(grupo=self.grupo, materia_prima=mp, quantidade_kg=1000)
        linha = CapacidadeProdutoGrupo.objects.create(
            grupo=self.grupo, produto=produto, maquinas=2, operadores=4, minutos_por_maquina=200
        )
        primeira_ordem = Producao.objects.create(
            grupo=self.grupo, produto=produto, rodada=1, quantidade_planejada=400
        )
        self.submeter(self.rodada)
        self.fechar(self.rodada)
        primeira_ordem.refresh_from_db()
        self.assertEqual(primeira_ordem.quantidade_produzida, 400)
        satisfacao = SatisfacaoRodadaGrupo.objects.get(grupo=self.grupo, rodada=1)
        self.assertEqual((satisfacao.carga, satisfacao.ajuste_carga, satisfacao.indice_final), (1, -6, 66))
        self.assertEqual(capacidade_linha_na_rodada(linha, 2, fracao_operadores=0.5), 197)

        rodada_2 = self.abrir_rodada(2)
        segunda_ordem = Producao.objects.create(
            grupo=self.grupo, produto=produto, rodada=2, quantidade_planejada=400
        )
        self.submeter(rodada_2)
        self.fechar(rodada_2)
        segunda_ordem.refresh_from_db()
        self.assertEqual(segunda_ordem.quantidade_produzida, 394)

    def test_ordem_sem_insumo_nao_gera_carga_no_fechamento(self):
        produto = Produto.objects.create(codigo="A", nome="A", tempo_producao_min=1)
        mp = MateriaPrima.objects.create(codigo="MP1", nome="MP1", preco_unitario=1)
        ComposicaoProduto.objects.create(produto=produto, materia_prima=mp, quantidade_por_unidade=1)
        CapacidadeProdutoGrupo.objects.create(
            grupo=self.grupo, produto=produto, maquinas=1, operadores=2, minutos_por_maquina=400
        )
        Producao.objects.create(grupo=self.grupo, produto=produto, rodada=1, quantidade_planejada=400)
        self.submeter(self.rodada)
        self.fechar(self.rodada)
        apurado = SatisfacaoRodadaGrupo.objects.get(grupo=self.grupo, rodada=1)
        self.assertEqual((apurado.carga, apurado.indice_final), (0, 72))

    def test_curva_de_carga_e_limite_da_reducao(self):
        for carga, pontos in (
            ("0", 0), ("0.50", 0), ("0.575", 1), ("0.65", 2), ("0.75", 2),
            ("0.80", 2), ("0.825", 1), ("0.85", 0), ("0.925", -3), ("1", -6)
        ):
            with self.subTest(carga=carga):
                self.assertEqual(pontos_por_carga(Decimal(carga)), pontos)
        self.assertEqual(fator_capacidade_satisfacao(Decimal("0")), Decimal("0.90"))
        self.assertEqual(fator_capacidade_satisfacao(Decimal("55")), Decimal("0.95"))
        self.assertEqual(fator_capacidade_satisfacao(Decimal("70")), Decimal("1.00"))
