from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.models import (
    Cidade,
    ComposicaoProduto,
    EstoqueMateriaPrima,
    EstoqueProduto,
    Grupo,
    MateriaPrima,
    Produto,
    Rodada,
    User,
)


class CatalogoTest(TestCase):
    def test_fichas_usam_receita_preco_fornecedores_e_estoque_do_cenario(self):
        ceo = User.objects.create_user(
            email_usuario="catalogo@example.com",
            nome_usuario="CEO",
            password="senha",
            tipo_usuario="lider_grupo",
        )
        grupo = Grupo.objects.create(nome="Equipe Atlas")
        grupo.membros.add(ceo)
        outra_equipe = Grupo.objects.create(nome="Equipe Cobalto")
        Rodada.objects.create(numero=1, fim=timezone.now() + timedelta(hours=1))

        mp1 = MateriaPrima.objects.create(
            codigo="MP1", nome="Liga do cenário", preco_unitario=Decimal("4.25")
        )
        mp2 = MateriaPrima.objects.create(
            codigo="MP2", nome="Matriz do cenário", preco_unitario=Decimal("5.50")
        )
        fortaleza = Cidade.objects.create(nome="Fortaleza", demanda=100, distancia_km=527)
        Cidade.objects.create(nome="Maceió", demanda=100, distancia_km=720)
        praca_sem_demanda = Cidade.objects.create(nome="Natal", demanda=0, distancia_km=0)
        mp1.fornecedores.add(fortaleza, praca_sem_demanda)
        produto = Produto.objects.create(
            codigo="B",
            nome="Produto do cenário",
            perecivel=True,
            validade_rodadas=1,
            tempo_producao_min=6,
        )
        ComposicaoProduto.objects.create(
            produto=produto, materia_prima=mp1, quantidade_por_unidade=Decimal("10")
        )
        ComposicaoProduto.objects.create(
            produto=produto, materia_prima=mp2, quantidade_por_unidade=Decimal("20")
        )
        EstoqueMateriaPrima.objects.create(grupo=grupo, materia_prima=mp1, quantidade_kg=110)
        EstoqueMateriaPrima.objects.create(grupo=grupo, materia_prima=mp2, quantidade_kg=221)
        EstoqueMateriaPrima.objects.create(
            grupo=outra_equipe, materia_prima=mp1, quantidade_kg=99999
        )
        EstoqueProduto.objects.create(grupo=grupo, produto=produto, rodada_entrada=1, quantidade=7)

        self.client.force_login(ceo)
        resposta = self.client.get(reverse("decisoes_rodada"), secure=True)

        self.assertContains(resposta, "Fichas de matérias-primas")
        self.assertContains(resposta, "MP1 — Liga-base")
        self.assertContains(resposta, "MP2 — Matriz técnica")
        campo_compra = resposta.context["compra_mp_form"].fields["materia_prima"]
        self.assertEqual(campo_compra.label_from_instance(mp1), "MP1 — Liga-base")
        guia = resposta.context["planejamento_compra"]
        self.assertEqual(guia["insumos"][mp1.pk]["saldo"], Decimal("110"))
        self.assertEqual(guia["insumos"][mp1.pk]["preco_kg"], Decimal("4.25"))
        self.assertEqual(guia["insumos"][mp1.pk]["fornecedores"], [fortaleza.pk])
        self.assertEqual(guia["fornecedores"][fortaleza.pk]["distancia"], Decimal("527"))
        self.assertContains(resposta, "Estimativa da compra")
        self.assertContains(resposta, "Chegada prevista")
        self.assertContains(resposta, "Composto Brisa")
        self.assertContains(resposta, "Produto do cenário")
        self.assertContains(resposta, "Vence no fechamento da rodada de produção")
        ficha_mp = resposta.context["catalogo"]["materias_primas"][0]
        self.assertEqual(ficha_mp["saldo"], Decimal("110"))
        self.assertEqual(ficha_mp["materia"].preco_unitario, Decimal("4.25"))
        self.assertEqual(ficha_mp["fornecedores"], [fortaleza])
        ficha_produto = resposta.context["catalogo"]["produtos"][0]
        self.assertEqual(ficha_produto["saldo"], 7)
        self.assertEqual(ficha_produto["peso"], Decimal("30"))
        self.assertEqual(ficha_produto["custo"], Decimal("152.50"))
        self.assertEqual(ficha_produto["produto"].tempo_producao_min, 6)
        self.assertEqual(ficha_produto["limite_insumos"], 11)
        self.assertEqual(ficha_produto["limitantes"], ["MP1 — Liga-base", "MP2 — Matriz técnica"])
