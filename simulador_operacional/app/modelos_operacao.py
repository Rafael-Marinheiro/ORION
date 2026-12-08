from decimal import Decimal

from django.conf import settings
from django.db import models

CENTAVOS = Decimal("0.01")


class TreinamentoRodadaGrupo(models.Model):
    grupo = models.ForeignKey("app.Grupo", on_delete=models.CASCADE, related_name="treinamentos")
    rodada = models.PositiveIntegerField()
    custo = models.DecimalField(max_digits=12, decimal_places=2)
    contratado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["grupo", "rodada"], name="uniq_treinamento_grupo_rodada"
            )
        ]


class InfraestruturaArmazenagemGrupo(models.Model):
    grupo = models.OneToOneField(
        "app.Grupo", on_delete=models.CASCADE, related_name="infraestrutura_armazenagem"
    )
    rodada_aquisicao = models.PositiveIntegerField()
    custo_aquisicao = models.DecimalField(max_digits=12, decimal_places=2)
    contratado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    @property
    def rodada_ativacao(self):
        return self.rodada_aquisicao + 1


class ProjetoSetorialGrupo(models.Model):
    class Setor(models.TextChoices):
        FRETE = "frete", "Frota ampliada"
        PRODUCAO = "producao", "Linhas automatizadas"
        TROCA_RAPIDA = "troca_rapida", "Ferramental de troca rápida"
        CELULA = "celula", "Célula de produção adicional"
        MANUTENCAO = "manutencao", "Manutenção preditiva"
        ESTANTES = "estantes", "Porta-paletes de alta densidade"
        BAIA_MP = "baia_mp", "Baia de matérias-primas"
        INVENTARIO = "inventario", "Inventário com rastreabilidade"
        CONSOLIDACAO = "consolidacao", "Terminal de consolidação"
        ROTAS = "rotas", "Transportadora reserva"
        DOCAS = "docas", "Docas de carga rápida"
        TREINAMENTO = "centro_treino", "Centro de treinamento"
        ERGONOMIA = "ergonomia", "Estações ergonômicas"
        RESERVA = "reserva", "Reserva de operadores polivalentes"
        # Catalogo v2, revisao de 07/12/2026. Os tres primeiros SUBSTITUEM
        # CELULA, ESTANTES e RESERVA; o quarto reformula TREINAMENTO. Os
        # codigos antigos NAO saem daqui: `choices` nao e restricao de banco,
        # e tirar um codigo nao apaga as linhas que o usam -- apenas faz
        # `Setor(codigo)` estourar e os filtros `setor__in` perderem turmas em
        # andamento, que pagaram pelo projeto. Ver MELHORIAS e LEGADO em
        # services/melhorias_fabrica.py: o que sai do catalogo e a OFERTA,
        # nao o conhecimento do codigo.
        DOSAGEM = "dosagem_inteligente", "Sistema de dosagem inteligente"
        ARMAZENAGEM_REGIONAL = "armazenagem_regional", "Centro de armazenagem regional"
        VALORIZACAO = "valorizacao", "Programa de valorização profissional"
        CAPACITACAO = "capacitacao_tecnica", "Centro de capacitação técnica"

    grupo = models.ForeignKey("app.Grupo", on_delete=models.CASCADE, related_name="projetos_setoriais")
    # Era 16, que nao cabe "armazenagem_regional" (20) nem os dois codigos de
    # 19 do catalogo v2. O SQLite nao reclamaria; o Postgres da producao sim.
    setor = models.CharField(max_length=32, choices=Setor.choices)
    linha = models.ForeignKey("app.Produto", null=True, blank=True, on_delete=models.PROTECT)
    # Escopo de praca, que so o centro de armazenagem regional usa. `linha`
    # nao serve: o desconto e por praca de destino, nao por linha de producao.
    praca = models.ForeignKey(
        "app.Cidade", null=True, blank=True, on_delete=models.PROTECT,
        related_name="projetos_setoriais",
    )
    investimento_maquinas = models.OneToOneField(
        "app.Investimento", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="projeto_fabrica",
    )
    rodada_aquisicao = models.PositiveIntegerField()
    custo_aquisicao = models.DecimalField(max_digits=12, decimal_places=2)
    contratado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    @property
    def rodada_ativacao(self):
        return self.rodada_aquisicao + 1

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["grupo", "setor"], name="uniq_projeto_setor_grupo")
        ]


class SatisfacaoRodadaGrupo(models.Model):
    grupo = models.ForeignKey(
        "app.Grupo", on_delete=models.CASCADE, related_name="satisfacao_funcionarios"
    )
    rodada = models.PositiveIntegerField()
    indice_anterior = models.DecimalField(max_digits=5, decimal_places=2)
    carga = models.DecimalField(max_digits=7, decimal_places=6)
    ajuste_carga = models.DecimalField(max_digits=4, decimal_places=2)
    ajuste_treinamento = models.PositiveSmallIntegerField()
    # Campo proprio em vez de somar em `ajuste_treinamento`: o programa de
    # valorizacao nao e treinamento, e o relatorio de satisfacao mostra as
    # parcelas separadas. Somar ali diria ao aluno que ele treinou.
    ajuste_valorizacao = models.PositiveSmallIntegerField(default=0)
    ajuste_eventos = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    afastamento_percentual = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    indice_final = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["grupo", "rodada"], name="uniq_satisfacao_grupo_rodada"
            )
        ]

    @property
    def carga_percent(self):
        """A carga em %, que e como a tela fala dela.

        Propriedade e nao campo: o valor ja esta em `carga`, e guardar o
        mesmo numero em duas escalas criaria a chance de as duas
        divergirem. O `floatformat` do Django nao multiplica por 100.
        """
        return self.carga * 100


class Financiamento(models.Model):
    """Emprestimo compulsorio de quem fecha a rodada com caixa negativo.

    REGRA NOVA, DE RAFAEL (07/12/2026), ainda sem ratificacao do Dr. Pio. A
    documentacao nao define emprestimo: o 11.3.d so cita "pagamentos e
    recebimentos relacionados a financiamentos" sem dizer o que sao, e o
    RN-09 do 5 trata caixa negativo restringindo investimento, nao emprestando.
    Ver JUROS_FINANCIAMENTO_* em parametros.py.

    O emprestimo nasce no fechamento, cobrindo exatamente o rombo, e nasce em
    UMA parcela -- a taxa mais baixa. A equipe pode reparcelar na tela de
    financiamento enquanto a primeira parcela nao foi cobrada; parcelar mais
    alivia a parcela e encarece a taxa.

    A amortizacao e constante: toda rodada paga principal/parcelas de
    principal, mais a taxa sobre o saldo devedor. E a conta que cabe na tela
    sem o aluno precisar de uma calculadora financeira.
    """

    grupo = models.ForeignKey(
        "app.Grupo", on_delete=models.CASCADE, related_name="financiamentos"
    )
    rodada_contratacao = models.PositiveIntegerField()
    valor_principal = models.DecimalField(max_digits=12, decimal_places=2)
    parcelas = models.PositiveSmallIntegerField(default=1)
    # Guardada na contratacao e na hora do reparcelamento. Nao e recalculada
    # no fechamento: mudar o parametro no meio do jogo nao pode reescrever o
    # custo de um emprestimo que a equipe ja aceitou.
    taxa_rodada = models.DecimalField(max_digits=5, decimal_places=4)
    saldo_devedor = models.DecimalField(max_digits=12, decimal_places=2)
    parcelas_pagas = models.PositiveSmallIntegerField(default=0)
    juros_pagos = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    quitado = models.BooleanField(default=False)
    rodada_quitacao = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["rodada_contratacao", "pk"]
        constraints = [
            # Um rombo por rodada: o fechamento apura o caixa uma vez, e dois
            # emprestimos compulsorios na mesma rodada seriam cobranca dupla.
            models.UniqueConstraint(
                fields=["grupo", "rodada_contratacao"],
                name="uniq_financiamento_grupo_rodada",
            )
        ]

    def __str__(self):
        return f"{self.grupo.nome} R{self.rodada_contratacao} R$ {self.valor_principal}"

    @property
    def parcelas_restantes(self):
        return max(0, self.parcelas - self.parcelas_pagas)

    @property
    def amortizacao(self):
        """Parcela de principal. A ultima leva o resto da divisao."""
        if self.parcelas_restantes <= 1:
            return self.saldo_devedor
        return (self.valor_principal / self.parcelas).quantize(CENTAVOS)

    @property
    def juros_da_proxima(self):
        return (self.saldo_devedor * self.taxa_rodada).quantize(CENTAVOS)

    @property
    def proxima_parcela(self):
        return self.amortizacao + self.juros_da_proxima
