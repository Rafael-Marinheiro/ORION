"""As quatro regras do catalogo v2 dos aprimoramentos.

REGRAS NOVAS, DE RAFAEL (07/12/2026), pendentes de ratificacao do Dr. Pio --
o 14 nao conhece nenhuma delas. Ver docs/MIGRACAO_APRIMORAMENTOS_V2.md.

Os quatro projetos novos substituem tres do catalogo anterior e reformulam um
quarto. O que estes testes cobrem, alem do efeito de cada um, e a parte que
nao se ve: os codigos aposentados continuam valendo para quem os comprou.
"""

from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.conf import settings

from django.test import TestCase
from django.utils import timezone

from app.models import (
    Cidade, ComposicaoProduto, Distribuicao, EstoqueMateriaPrima, GameConfig,
    Grupo, Jogo, MateriaPrima, Produto, Rodada, User,
)
from app.modelos_operacao import ProjetoSetorialGrupo
from app.services.estoque import (
    consumir_materia_prima_para_producao, maximo_produzivel_por_insumo,
)
from app.services.melhorias_fabrica import (
    CONHECIDOS, LEGADO, MELHORIAS, Setor, medicao_publicada, projetos_novos_ativos,
)
from app.services.operacao_piloto import (
    CUSTO_TREINAMENTO, _variacao_satisfacao, comprar_treinamento, custo_treinamento,
    efeitos_armazenagem, taxa_armazenagem_da_praca,
)

ZERO = Decimal("0")


class BaseV2(TestCase):
    def setUp(self):
        self.config = GameConfig.objects.create(
            infraestrutura=True, pessoas=True, numero_rodadas=10,
        )
        self.jogo = Jogo.objects.create(nome="Catálogo v2", config=self.config)
        self.grupo = Grupo.objects.create(nome="Equipe V2", jogo=self.jogo, capital=1000000)
        self.ceo = User.objects.create_user(
            "v2@turma.test", "CEO", "senha-de-teste", tipo_usuario="lider_grupo",
        )
        self.grupo.membros.add(self.ceo)
        self.a = Produto.objects.create(codigo="A", nome="Atlas", tempo_producao_min=10)
        self.mp = MateriaPrima.objects.create(codigo="MP1", nome="Liga", preco_unitario=3)
        ComposicaoProduto.objects.create(
            produto=self.a, materia_prima=self.mp, quantidade_por_unidade=300,
        )

    def projeto(self, setor, *, linha=None, praca=None, rodada=1):
        return ProjetoSetorialGrupo.objects.create(
            grupo=self.grupo, setor=setor, linha=linha, praca=praca,
            rodada_aquisicao=rodada, custo_aquisicao=Decimal("1"), contratado_por=self.ceo,
        )


class CatalogoTest(BaseV2):
    def test_catalogo_oferta_doze_e_le_dezesseis(self):
        self.assertEqual(len(MELHORIAS), 12)
        self.assertEqual(len(LEGADO), 4)
        self.assertEqual(len(CONHECIDOS), 16)
        for codigo in (Setor.CELULA, Setor.ESTANTES, Setor.RESERVA, Setor.TREINAMENTO):
            self.assertNotIn(codigo, MELHORIAS)
            self.assertIn(codigo, CONHECIDOS)

    def test_projeto_aposentado_continua_ativo_para_quem_comprou(self):
        """O risco maior da revisao: a equipe paga e o efeito desaparece.

        `projetos_novos_ativos` filtra por `setor__in`. Se o filtro fosse o
        catalogo ofertado, uma turma na rodada 5 que comprou a celula na 2
        perderia os 800 minutos sem nenhum erro aparecer em lugar nenhum.
        """
        self.projeto(Setor.CELULA, linha=self.a)
        self.assertIn(Setor.CELULA, projetos_novos_ativos(self.grupo, 2))

    def test_medicao_antiga_continua_com_nome(self):
        dados = {"ganhos": {Setor.CELULA: {"min nominais": "400"}}}
        publicada = medicao_publicada(dados)
        self.assertEqual(publicada[0]["nome"], "Célula de produção adicional")

    def test_codigos_novos_cabem_no_campo(self):
        maior = max(len(codigo) for codigo in Setor.values)
        self.assertLessEqual(
            maior, ProjetoSetorialGrupo._meta.get_field("setor").max_length
        )


class DosagemInteligenteTest(BaseV2):
    """-5% de consumo de insumos na linha escolhida."""

    def setUp(self):
        super().setUp()
        EstoqueMateriaPrima.objects.create(
            grupo=self.grupo, materia_prima=self.mp, quantidade_kg=Decimal("2850"),
        )

    def test_sem_projeto_o_teto_e_o_da_composicao(self):
        self.assertEqual(maximo_produzivel_por_insumo(self.grupo, self.a, 2), 9)

    def test_com_projeto_o_teto_sobe(self):
        self.projeto(Setor.DOSAGEM, linha=self.a)
        self.assertEqual(maximo_produzivel_por_insumo(self.grupo, self.a, 2), 10)

    def test_o_consumo_cai_cinco_por_cento(self):
        self.projeto(Setor.DOSAGEM, linha=self.a)
        medicoes = {}
        ok, erro = consumir_materia_prima_para_producao(
            self.grupo, self.a, 10, rodada=2, medicoes=medicoes,
        )
        self.assertTrue(ok, erro)
        saldo = EstoqueMateriaPrima.objects.get(grupo=self.grupo).quantidade_kg
        self.assertEqual(saldo, Decimal("0"))
        self.assertEqual(Decimal(medicoes[Setor.DOSAGEM]["kg de insumo economizados"]), 150)

    def test_outra_linha_nao_aproveita(self):
        outro = Produto.objects.create(codigo="B", nome="Brisa", tempo_producao_min=10)
        ComposicaoProduto.objects.create(
            produto=outro, materia_prima=self.mp, quantidade_por_unidade=300,
        )
        self.projeto(Setor.DOSAGEM, linha=self.a)
        self.assertEqual(maximo_produzivel_por_insumo(self.grupo, outro, 2), 9)

    def test_teto_e_consumo_usam_o_mesmo_fator(self):
        """Se divergissem, a linha produziria menos do que o estoque sustenta.

        O teto diria 10 e o consumo cobraria de 10 unidades cheias: faltaria
        insumo no meio do fechamento, e o aluno veria "matéria-prima" como
        limitador em uma rodada que tinha material de sobra.
        """
        self.projeto(Setor.DOSAGEM, linha=self.a)
        teto = maximo_produzivel_por_insumo(self.grupo, self.a, 2)
        ok, erro = consumir_materia_prima_para_producao(
            self.grupo, self.a, teto, aplicar_consumo=False, rodada=2,
        )
        self.assertTrue(ok, erro)


class ArmazenagemRegionalTest(BaseV2):
    """Taxa de 2% para 1,5% sobre o estoque elegivel de uma praca."""

    def setUp(self):
        super().setUp()
        self.praca = Cidade.objects.create(nome="Recife", distancia_km=290, demanda=100)
        self.outra = Cidade.objects.create(nome="Fortaleza", distancia_km=527, demanda=100)
        # 100 unidades de A a R$ 900 de custo unitario (300 kg x R$ 3).
        for cidade in (self.praca, self.outra):
            Distribuicao.objects.create(
                grupo=self.grupo, produto=self.a, cidade=cidade, rodada=1,
                quantidade=100, preco_unitario=Decimal("1500"),
                custo_transporte=ZERO, estoque_local=True,
            )

    def test_sem_projeto_nao_ha_desconto(self):
        self.assertEqual(taxa_armazenagem_da_praca(self.grupo, 2), ZERO)
        self.assertEqual(efeitos_armazenagem(self.grupo, 2, ZERO), (ZERO, ZERO))

    def test_desconta_um_quarto_da_taxa_da_praca_escolhida(self):
        self.projeto(Setor.ARMAZENAGEM_REGIONAL, praca=self.praca)
        # 100 x 900 = 90.000 de estoque; 2% = 1.800 de taxa; 25% = 450.
        self.assertEqual(taxa_armazenagem_da_praca(self.grupo, 2), Decimal("1800"))
        medicoes = {}
        manutencao, economia = efeitos_armazenagem(self.grupo, 2, ZERO, medicoes=medicoes)
        self.assertEqual(manutencao, ZERO)
        self.assertEqual(economia, Decimal("450.00"))
        self.assertEqual(
            Decimal(medicoes[Setor.ARMAZENAGEM_REGIONAL]["R$ de armazenagem evitada"]), 450
        )

    def test_a_outra_praca_paga_a_taxa_cheia(self):
        """O desconto e de uma praca, nao da rede. A base exclui a outra."""
        self.projeto(Setor.ARMAZENAGEM_REGIONAL, praca=self.outra)
        Distribuicao.objects.filter(cidade=self.outra).update(quantidade=50)
        self.assertEqual(taxa_armazenagem_da_praca(self.grupo, 2), Decimal("900"))

    def test_produto_nao_elegivel_fica_fora(self):
        b = Produto.objects.create(codigo="B", nome="Brisa", tempo_producao_min=10)
        ComposicaoProduto.objects.create(
            produto=b, materia_prima=self.mp, quantidade_por_unidade=630,
        )
        Distribuicao.objects.filter(cidade=self.praca).update(produto=b)
        self.projeto(Setor.ARMAZENAGEM_REGIONAL, praca=self.praca)
        self.assertEqual(taxa_armazenagem_da_praca(self.grupo, 2), ZERO)


class ValorizacaoProfissionalTest(BaseV2):
    """+2 pontos com producao efetiva e carga entre 65% e 80%."""

    def variacao(self, carga, projetos):
        return _variacao_satisfacao(
            Decimal("70"), Decimal(carga), False, projetos, None,
        )

    def test_carga_na_faixa_rende_dois_pontos(self):
        projetos = {Setor.VALORIZACAO: object()}
        dentro = self.variacao("0.70", projetos)
        self.assertEqual(dentro["ajuste_valorizacao"], 2)
        sem = self.variacao("0.70", {})
        self.assertEqual(sem["ajuste_valorizacao"], 0)
        self.assertEqual(dentro["indice_final"] - sem["indice_final"], 2)

    def test_fora_da_faixa_nao_rende(self):
        projetos = {Setor.VALORIZACAO: object()}
        for carga in ("0.40", "0.64", "0.81", "0.95"):
            self.assertEqual(self.variacao(carga, projetos)["ajuste_valorizacao"], 0, carga)

    def test_sem_producao_nao_rende(self):
        """Carga zero e o que o fechamento apura quando nada foi produzido.

        `apurar_satisfacao` mede a carga com `somente_linhas_operadas=True`:
        linha que produziu zero nao entra na conta. Nao ha como a fabrica
        estar parada e a carga cair na faixa.
        """
        self.assertEqual(
            self.variacao("0", {Setor.VALORIZACAO: object()})["ajuste_valorizacao"], 0
        )

    def test_respeita_o_teto_de_cem(self):
        """Com o indice no teto, o programa nao credita ganho nenhum.

        Em 99 pontos a propria carga de 70% ja soma 2 e encosta no teto de
        100. Os 2 pontos da valorizacao nao cabem, e o relatorio nao os
        publica: o ganho medido e sempre o que o teto deixou passar, nunca o
        valor nominal da regra.
        """
        medicoes = {}
        resultado = _variacao_satisfacao(
            Decimal("99"), Decimal("0.70"), False, {Setor.VALORIZACAO: object()}, medicoes,
        )
        self.assertEqual(resultado["indice_final"], 100)
        self.assertEqual(resultado["ajuste_valorizacao"], 2)
        self.assertNotIn(str(Setor.VALORIZACAO), medicoes)

    def test_abaixo_do_teto_o_ganho_e_publicado(self):
        medicoes = {}
        _variacao_satisfacao(
            Decimal("70"), Decimal("0.70"), False, {Setor.VALORIZACAO: object()}, medicoes,
        )
        self.assertEqual(
            Decimal(medicoes[str(Setor.VALORIZACAO)]["pontos de satisfação"]), Decimal("2")
        )


class CapacitacaoTecnicaTest(BaseV2):
    """Treinamento de R$ 12.000 para R$ 9.000, mantendo os 5 pontos."""

    def test_sem_projeto_o_treinamento_custa_doze_mil(self):
        self.assertEqual(custo_treinamento(self.grupo, 2), CUSTO_TREINAMENTO)

    def test_com_projeto_custa_nove_mil(self):
        self.projeto(Setor.CAPACITACAO)
        self.assertEqual(custo_treinamento(self.grupo, 2), Decimal("9000"))

    def test_a_compra_debita_o_valor_reduzido(self):
        self.projeto(Setor.CAPACITACAO)
        rodada = Rodada.objects.create(
            jogo=self.jogo, numero=2, fim=timezone.now() + timedelta(hours=1),
            sorteio_evento=False,
        )
        capital = self.grupo.capital
        treinamento = comprar_treinamento(grupo=self.grupo, rodada=rodada, usuario=self.ceo)
        self.grupo.refresh_from_db()
        self.assertEqual(treinamento.custo, Decimal("9000"))
        self.assertEqual(capital - self.grupo.capital, Decimal("9000"))

    def test_o_centro_antigo_nao_muda_de_regra(self):
        """Quem comprou o centro de treinamento continua com os +2 pontos.

        Sao projetos diferentes, e nao um renomeado: trocar a regra no meio
        do jogo mudaria o que a equipe pagou para ter.
        """
        self.projeto(Setor.TREINAMENTO)
        self.assertEqual(custo_treinamento(self.grupo, 2), CUSTO_TREINAMENTO)
        resultado = _variacao_satisfacao(
            Decimal("70"), Decimal("0.70"), True, {Setor.TREINAMENTO: object()}, None,
        )
        self.assertEqual(resultado["ajuste_treinamento"], 7)


class ArteDosAprimoramentosTest(TestCase):
    """Todo aprimoramento declarado com arte tem o arquivo no disco.

    Em 08/12/2026 quatro nao tinham: `COM_ARTE` ja listava os doze do
    catalogo v2, mas `dosagem_inteligente`, `armazenagem_regional`,
    `valorizacao` e `capacitacao_tecnica` nunca foram copiados para
    `static/img/melhorias/`. A tela servia quatro imagens quebradas e a
    suite passava -- ela contava cartoes, nao arquivos.
    """

    PASTA = Path(settings.BASE_DIR).parent / "static" / "img" / "melhorias"

    def test_cada_codigo_com_arte_tem_o_webp(self):
        from app.services.melhorias_fabrica import COM_ARTE

        faltando = [s.value for s in COM_ARTE if not (self.PASTA / f"{s.value}.webp").exists()]
        self.assertEqual(faltando, [], f"sem arte em static/img/melhorias/: {faltando}")

    def test_nao_sobra_arte_sem_dono(self):
        """Arte de codigo que ninguem renderiza e peso morto no deploy.

        O template so emite <img> para `item.tem_arte`, isto e, para
        `COM_ARTE`. Um .webp fora dessa lista nunca chega ao navegador.
        """
        from app.services.melhorias_fabrica import COM_ARTE

        esperados = {s.value for s in COM_ARTE}
        orfas = sorted(p.name for p in self.PASTA.glob("*.webp") if p.stem not in esperados)
        self.assertEqual(orfas, [], f"arte sem aprimoramento correspondente: {orfas}")


class TelaDeSatisfacaoTest(TestCase):
    """O que a tela de satisfacao mostra das parcelas do indice.

    Ate 08/12/2026 ela omitia tres coisas: a valorizacao profissional, que
    nao aparecia em lugar nenhum apesar de custar R$ 7.000; a carga, que e
    a alavanca que a equipe controla; e o quanto a trava de 0-100 cortou,
    sem o que as parcelas exibidas nao fecham com o total.
    """

    def test_a_projecao_traz_a_valorizacao(self):
        from app.services.operacao_piloto import _variacao_satisfacao

        r = _variacao_satisfacao(
            Decimal("70"), Decimal("0.70"), False, {Setor.VALORIZACAO: object()},
        )
        self.assertEqual(r["ajuste_valorizacao"], 2)
        self.assertEqual(r["indice_final"], Decimal("74"))

    def test_a_carga_sai_em_percentual(self):
        from app.services.operacao_piloto import _variacao_satisfacao

        r = _variacao_satisfacao(Decimal("70"), Decimal("0.70"), False)
        self.assertEqual(r["carga_percent"], Decimal("70.00"))

    def test_o_que_o_teto_corta_fica_registrado(self):
        """Com 99 e +5 de treinamento, 4 pontos nao cabem."""
        from app.services.operacao_piloto import _variacao_satisfacao

        r = _variacao_satisfacao(Decimal("99"), Decimal("0"), True)
        self.assertEqual(r["indice_final"], Decimal("100"))
        self.assertEqual(r["pontos_no_limite"], Decimal("4.00"))

    def test_sem_corte_o_campo_e_zero(self):
        from app.services.operacao_piloto import _variacao_satisfacao

        r = _variacao_satisfacao(Decimal("70"), Decimal("0"), True)
        self.assertEqual(r["indice_final"], Decimal("75"))
        self.assertEqual(r["pontos_no_limite"], Decimal("0.00"))

    def test_carga_percent_do_historico(self):
        """O historico sao linhas do banco, nao o dict da projecao."""
        from app.modelos_operacao import SatisfacaoRodadaGrupo

        linha = SatisfacaoRodadaGrupo(carga=Decimal("0.653333"))
        self.assertEqual(linha.carga_percent.quantize(Decimal("0.01")), Decimal("65.33"))


class ClimaMoveProducaoEAfastamentoTest(TestCase):
    """A satisfacao nos dois sentidos.

    REGRA NOVA, DE RAFAEL (08/12/2026), pendente de ratificacao: ate aqui o
    clima so sabia punir -- abaixo de 70 a capacidade caia, acima disso nada
    acontecia -- e faltar ao servico era consequencia exclusiva de evento.
    Agora equipe satisfeita produz mais e falta menos; equipe desmotivada
    produz menos e, abaixo de 40, comeca a faltar.
    """

    def setUp(self):
        self.config = GameConfig.objects.create(pessoas=True, numero_rodadas=5)
        self.jogo = Jogo.objects.create(nome="Clima", config=self.config)
        self.grupo = Grupo.objects.create(nome="Equipe Clima", jogo=self.jogo, capital=1000000)

    def clima(self, rodada, indice):
        from app.modelos_operacao import SatisfacaoRodadaGrupo

        SatisfacaoRodadaGrupo.objects.create(
            grupo=self.grupo, rodada=rodada, indice_anterior=Decimal("72"),
            carga=Decimal("0"), ajuste_carga=Decimal("0"), ajuste_treinamento=0,
            indice_final=Decimal(indice),
        )

    def test_a_capacidade_e_simetrica_em_torno_de_70(self):
        from app.services.operacao_piloto import fator_capacidade_satisfacao as fator

        self.assertEqual(fator(Decimal("70")), Decimal("1"))
        self.assertEqual(fator(Decimal("100")), Decimal("1.10"))
        self.assertEqual(fator(Decimal("40")), Decimal("0.90"))

    def test_a_perda_de_capacidade_tem_piso(self):
        """Desmotivacao reduz o rendimento, nao fecha a fabrica."""
        from app.services.operacao_piloto import fator_capacidade_satisfacao as fator

        self.assertEqual(fator(Decimal("0")), Decimal("0.90"))

    def test_so_abaixo_de_40_comeca_a_faltar_gente(self):
        from app.services.operacao_piloto import afastamento_por_clima

        self.assertEqual(afastamento_por_clima(Decimal("40")), Decimal("0.00"))
        self.assertEqual(afastamento_por_clima(Decimal("20")), Decimal("10.00"))
        self.assertEqual(afastamento_por_clima(Decimal("0")), Decimal("20.00"))

    def test_clima_ruim_afasta_sem_evento_nenhum(self):
        from app.services.operacao_piloto import fracao_de_operadores_no_posto

        self.clima(1, Decimal("10"))
        self.assertEqual(
            fracao_de_operadores_no_posto(self.grupo, 2), Decimal("0.85")
        )

    def test_clima_bom_nao_afasta_ninguem(self):
        from app.services.operacao_piloto import fracao_de_operadores_no_posto

        self.clima(1, Decimal("90"))
        self.assertEqual(fracao_de_operadores_no_posto(self.grupo, 2), Decimal("1"))

    def test_equipe_satisfeita_encurta_o_afastamento_do_evento(self):
        """Com 100 de satisfacao, metade de quem faltaria pelo evento aparece."""
        from app.services.operacao_piloto import _fracao_com_clima

        self.assertEqual(_fracao_com_clima(0.80, Decimal("100")), Decimal("0.90"))
        self.assertEqual(_fracao_com_clima(0.80, Decimal("70")), Decimal("0.80"))

    def test_evento_e_clima_se_somam(self):
        """Uma greve nao cancela a desmotivacao: 20% de evento mais 20% de clima."""
        from app.services.operacao_piloto import _fracao_com_clima

        self.assertEqual(_fracao_com_clima(0.80, Decimal("0")), Decimal("0.60"))

    def test_sem_o_modulo_de_pessoas_o_clima_nao_existe(self):
        from app.services.operacao_piloto import fracao_de_operadores_no_posto

        self.config.pessoas = False
        self.config.save(update_fields=["pessoas"])
        self.clima(1, Decimal("0"))
        self.assertEqual(fracao_de_operadores_no_posto(self.grupo, 2), 1.0)
