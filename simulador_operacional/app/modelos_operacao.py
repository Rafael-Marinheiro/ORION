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

    grupo = models.ForeignKey("app.Grupo", on_delete=models.CASCADE, related_name="projetos_setoriais")
    setor = models.CharField(max_length=10, choices=Setor.choices)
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
    indice_final = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["grupo", "rodada"], name="uniq_satisfacao_grupo_rodada"
            )
        ]
