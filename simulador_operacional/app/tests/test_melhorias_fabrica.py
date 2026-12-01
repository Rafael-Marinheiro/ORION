from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.models import (
    CapacidadeProdutoGrupo, Cidade, CompraMateriaPrima, ComposicaoProduto,
    ConsolidadoRodadaGrupo, Decisao, Distribuicao, EstoqueMateriaPrima, EstoqueProduto,
    Evento, EventoRodada, GameConfig, Grupo, Investimento, Jogo, MateriaPrima,
    Produto, Producao, Rodada, SatisfacaoRodadaGrupo, User,
)
from app.services.dre import conferir_dre
from app.services.investimentos import limite_de_expansao
from app.services.melhorias_fabrica import MELHORIAS, Setor


class MelhoriasFabricaTest(TestCase):
    def setUp(self):
        self.config = GameConfig.objects.create(
            infraestrutura=True, pessoas=True, eventos_estendidos=True, numero_rodadas=5,
        )
        self.jogo = Jogo.objects.create(nome="Laboratório de fábrica", config=self.config)
        self.grupo = Grupo.objects.create(nome="Equipe A", jogo=self.jogo, capital=2000000)
        self.ceo = User.objects.create_user(
            "fabrica@turma.test", "CEO", "senha-de-teste", tipo_usuario="lider_grupo",
        )
        self.grupo.membros.add(self.ceo)
        self.client.force_login(self.ceo)
        self.a = Produto.objects.create(codigo="A", nome="Atlas", tempo_producao_min=10)
        self.b = Produto.objects.create(codigo="B", nome="Brisa", tempo_producao_min=10)
        self.mp = MateriaPrima.objects.create(codigo="MP1", nome="Liga", preco_unitario=3)
        ComposicaoProduto.objects.create(produto=self.a, materia_prima=self.mp, quantidade_por_unidade=300)
        for produto, maquinas in [(self.a, 10), (self.b, 5)]:
            CapacidadeProdutoGrupo.objects.create(
                grupo=self.grupo, produto=produto, maquinas=maquinas, operadores=maquinas * 2,
                minutos_por_maquina=400,
            )

    def rodada(self, numero):
        return Rodada.objects.create(
            jogo=self.jogo, numero=numero, fim=timezone.now() + timedelta(hours=1),
            sorteio_evento=False,
        )

    def fechar(self, rodada):
        Decisao.objects.create(grupo=self.grupo, rodada=rodada.numero, descricao="Submissão")
        Rodada.objects.filter(pk=rodada.pk).update(fim=timezone.now() - timedelta(seconds=1))
        call_command("fechar_rodadas", stdout=StringIO())
        return ConsolidadoRodadaGrupo.objects.get(grupo=self.grupo, rodada=rodada.numero)

    def comprar(self, rodada, setor, linha=None):
        url = reverse("contratar_projeto_setorial", args=(rodada.pk, setor))
        return self.client.post(url, {"linha": linha.pk} if linha else {}, secure=True)

    def evento(self, rodada, nome, *, modo="estado", efeito="", tipo="custo_producao", impacto=0, retencao=0):
        evento = Evento.objects.create(
            nome=nome, modo_aplicacao=modo, efeito_estado=efeito, tipo=tipo,
            impacto_percentual=impacto, retencao_entregas_percent=retencao,
            extensao=True,
        )
        EventoRodada.objects.create(rodada=rodada.numero, jogo=self.jogo, evento=evento)
        return evento

    def test_dozes_projetos_ativam_e_registram_impactos_reais(self):
        primeira = self.rodada(1)
        self.assertEqual(len(MELHORIAS), 12)
        for setor, ficha in MELHORIAS.items():
            resposta = self.comprar(primeira, setor, self.a if ficha.precisa_linha else None)
            self.assertEqual(resposta.status_code, 302)
        self.comprar(primeira, Setor.DOCAS)
        self.grupo.refresh_from_db()
        self.assertEqual(self.grupo.capital, Decimal("1899500"))
        self.assertEqual(limite_de_expansao(self.grupo)["compradas"], 2)
        self.assertEqual(self.grupo.projetos_setoriais.count(), 12)
        Investimento.objects.create(
            grupo=self.grupo, rodada=1, rodada_ativacao=2, categoria="rh",
            produto=self.a, quantidade=4, valor=0,
        )
        painel = self.client.get(reverse("painel_grupo"), secure=True)
        self.assertNotContains(painel, "o-melhoria-arte--planta")
        rs1 = self.fechar(primeira)
        self.assertEqual(rs1.custo_melhorias_fabrica, 100500)
        self.assertEqual(len(rs1.melhorias_fabrica["compras"]), 12)
        self.assertEqual(rs1.melhorias_fabrica["ganhos"], {})
        self.assertEqual(conferir_dre(rs1), 0)

        segunda = self.rodada(2)
        treino = reverse("contratar_treinamento", args=(segunda.pk,))
        self.client.post(treino, secure=True)
        fortaleza = Cidade.objects.create(nome="Fortaleza", distancia_km=527, demanda=100)
        self.evento(segunda, "Retenção em estrada", modo="percentual", tipo="custo_transporte", retencao=30)
        self.evento(segunda, "Falha parcial", efeito="falha_parcial", impacto=20)
        self.evento(segunda, "Avaria na fábrica", efeito="quebra_estoque", tipo="perda_estoque", impacto=10)
        self.evento(segunda, "Surto com afastamento", modo="decisao", efeito="afastamento_equipe", tipo="greve", impacto=25)
        EstoqueMateriaPrima.objects.create(grupo=self.grupo, materia_prima=self.mp, quantidade_kg=330000)
        EstoqueProduto.objects.create(grupo=self.grupo, produto=self.a, rodada_entrada=1, quantidade=1800)
        Producao.objects.create(grupo=self.grupo, produto=self.a, rodada=2, quantidade_planejada=480)
        CompraMateriaPrima.objects.create(
            grupo=self.grupo, materia_prima=self.mp, cidade_fornecedora=fortaleza,
            rodada_pedido=2, rodada_recebimento=3, quantidade_kg=1000,
            preco_unitario=3, valor_total=3000,
        )
        for preco in (1500, 1600):
            Distribuicao.objects.create(
                grupo=self.grupo, produto=self.a, cidade=fortaleza, rodada=2,
                quantidade=20, preco_unitario=preco, custo_transporte=0,
            )

        previsao = self.client.get(reverse("painel_grupo"), secure=True)
        self.assertContains(previsao, "o-melhoria-arte--planta", count=12)
        self.assertContains(previsao, "Célula de produção adicional")

        rs2 = self.fechar(segunda)
        self.assertEqual(conferir_dre(rs2), 0)
        self.assertEqual(rs2.custo_melhorias_fabrica, 0)
        self.assertEqual(Producao.objects.get(grupo=self.grupo, rodada=2).quantidade_produzida, 427)
        self.assertEqual(SatisfacaoRodadaGrupo.objects.get(grupo=self.grupo, rodada=2).indice_final, 75)
        envios = Distribuicao.objects.filter(grupo=self.grupo, rodada=2)
        self.assertEqual(sum(envios.values_list("custo_transporte", flat=True)), 3035)
        self.assertEqual(set(envios.values_list("preco_unitario", flat=True)), {1500, 1600})
        self.assertEqual(rs2.total_vendido, 30)
        medicao = rs2.melhorias_fabrica["ganhos"]
        self.assertEqual(set(medicao), set(MELHORIAS))
        self.assertEqual(Decimal(medicao[Setor.CELULA]["min nominais disponíveis"]), 400)
        self.assertEqual(Decimal(medicao[Setor.TROCA_RAPIDA]["min equivalentes disponíveis"]), 352)
        self.assertEqual(Decimal(medicao[Setor.MANUTENCAO]["min recuperados"]), Decimal("475.20"))
        self.assertEqual(Decimal(medicao[Setor.BAIA_MP]["R$ de armazenagem evitada"]), 1080)
        self.assertEqual(Decimal(medicao[Setor.ESTANTES]["R$ de armazenagem evitada"]), 1080)
        self.assertEqual(Decimal(medicao[Setor.CONSOLIDACAO]["R$ de frete evitado"]), 3135)
        self.assertEqual(Decimal(medicao[Setor.DOCAS]["R$ de frete evitado"]), 100)
        self.assertEqual(Decimal(medicao[Setor.ROTAS]["un. entregues no prazo"]), 2)
        self.assertEqual(Decimal(medicao[Setor.ROTAS]["kg de insumos entregues no prazo"]), 60)
        self.assertEqual(Decimal(medicao[Setor.RESERVA]["min recuperados"]), 800)
        relatorio = self.client.get(reverse("relatorios"), {"rodada": 2, "grupo": self.grupo.pk}, secure=True)
        self.assertContains(relatorio, "Ganhos das melhorias na rodada")
        self.assertContains(relatorio, "kg de insumos entregues no prazo")

    def test_mapa_posiciona_pecas_na_linha_comprada_e_nas_baias_do_setor(self):
        c = Produto.objects.create(codigo="C", nome="Conjunto C", tempo_producao_min=10)
        primeira = self.rodada(1)
        linhas_escolhidas = {
            Setor.TROCA_RAPIDA: self.a, Setor.CELULA: self.b, Setor.MANUTENCAO: c,
        }
        tela_inicial = self.client.get(reverse("decisoes_rodada"), secure=True)
        self.assertContains(tela_inicial, 'id="posicoes-celula"')
        self.assertContains(tela_inicial, 'data-codigo-linha="C"')
        for setor in MELHORIAS:
            self.comprar(primeira, setor, linhas_escolhidas.get(setor))
        self.fechar(primeira)
        self.rodada(2)
        painelfabrica = self.client.get(reverse("painel_grupo"), secure=True)
        self.assertEqual(painelfabrica.status_code, 200)
        self.assertContains(painelfabrica, "orion-fabrica-setorial.png", count=1)
        self.assertContains(painelfabrica, "o-melhoria-arte--planta", count=12)
        for setor, linha in linhas_escolhidas.items():
            self.assertContains(painelfabrica, f'data-peca="{setor}" data-linha="{linha.codigo}"')
        areas = painelfabrica.context["melhorias_da_fabrica"]
        limites = {
            "Produção": (23, 55, 23, 56.6),
            "Armazém": (60, 91, 29.9, 40.6),
            "Expedição": (61, 87, 56, 74),
            "Equipe": (13, 57, 64.5, 79),
        }
        for area, itens in areas.items():
            xmin, xmax, ymin, ymax = limites[area]
            self.assertEqual(len(itens), 3)
            for item in itens:
                local = item["local"]
                self.assertGreaterEqual(local["x"] - local["largura"] / 2, xmin)
                self.assertLessEqual(local["x"] + local["largura"] / 2, xmax)
                self.assertGreaterEqual(local["y"], ymin)
                self.assertLessEqual(local["y"], ymax)
        alvos = {item["linha_codigo"]: item["local"]["y"] for item in areas["Produção"]}
        self.assertEqual(set(alvos), {"A", "B", "C"})
        self.assertLess(alvos["A"], alvos["B"])
        self.assertLess(alvos["B"], alvos["C"])

    def test_acidente_afasta_e_reduz_satisfacao_por_duas_rodadas(self):
        from app.services.catalogo_clima import dados_eventos_clima
        from app.services.eventos import impactos_na_equipe

        rival = Grupo.objects.create(nome="Equipe com carga moderada", jogo=self.jogo, capital=1000000)
        for grupo, carga in [(self.grupo, Decimal("0.90")), (rival, Decimal("0.70"))]:
            SatisfacaoRodadaGrupo.objects.create(
                grupo=grupo, rodada=1, indice_anterior=85, indice_final=85,
                carga=carga, ajuste_carga=0, ajuste_treinamento=0,
            )
        linha = self.grupo.capacidades_produto.get(produto=self.a)
        linha.maquinas = 20
        linha.operadores = 40
        linha.save(update_fields=["maquinas", "operadores"])
        EstoqueMateriaPrima.objects.create(grupo=self.grupo, materia_prima=self.mp, quantidade_kg=600000)
        acidente = Evento.objects.create(nome="Acidente de trabalho", **dict(dados_eventos_clima())["Acidente de trabalho"])
        for numero, pontos, afastamento, produzidas in [(2, -6, 10, 720), (3, -3, 5, 760)]:
            rodada = self.rodada(numero)
            if numero == 2:
                EventoRodada.objects.create(jogo=self.jogo, rodada=2, evento=acidente)
            self.assertEqual(impactos_na_equipe(rival, numero), [])
            consulta = self.client.get(reverse("decisoes_rodada"), secure=True)
            self.assertContains(consulta, "Impacto dos eventos na sua equipe")
            Producao.objects.create(grupo=self.grupo, rodada=numero, produto=self.a, quantidade_planejada=800)
            self.fechar(rodada)
            clima = SatisfacaoRodadaGrupo.objects.get(grupo=self.grupo, rodada=numero)
            self.assertEqual((clima.ajuste_eventos, clima.afastamento_percentual), (pontos, afastamento))
            self.assertEqual(
                Producao.objects.get(grupo=self.grupo, rodada=numero).quantidade_produzida, produzidas,
            )
        self.assertEqual(impactos_na_equipe(self.grupo, 4), [])

    def test_exige_linha_valida_com_modulos_e_rodada_seguinte(self):
        self.config.pessoas = False
        self.config.eventos_estendidos = False
        self.config.produtos_habilitados = "A"
        self.config.numero_rodadas = 3
        self.config.save()
        rodada = self.rodada(1)
        self.comprar(rodada, Setor.TROCA_RAPIDA, self.b)
        self.comprar(rodada, Setor.CELULA)
        self.comprar(rodada, Setor.TREINAMENTO)
        self.comprar(rodada, Setor.MANUTENCAO, self.a)
        self.assertFalse(self.grupo.projetos_setoriais.exists())
        self.comprar(rodada, Setor.TROCA_RAPIDA, self.a)
        self.assertEqual(self.grupo.projetos_setoriais.get().linha, self.a)
        self.fechar(rodada)
        ultima = self.rodada(3)
        self.comprar(ultima, Setor.BAIA_MP)
        self.assertFalse(self.grupo.projetos_setoriais.filter(setor=Setor.BAIA_MP).exists())
