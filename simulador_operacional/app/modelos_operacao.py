from django.conf import settings
from django.db import models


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

    grupo = models.ForeignKey("app.Grupo", on_delete=models.CASCADE, related_name="projetos_setoriais")
    setor = models.CharField(max_length=16, choices=Setor.choices)
    linha = models.ForeignKey("app.Produto", null=True, blank=True, on_delete=models.PROTECT)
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
    ajuste_eventos = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    afastamento_percentual = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    indice_final = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["grupo", "rodada"], name="uniq_satisfacao_grupo_rodada"
            )
        ]
