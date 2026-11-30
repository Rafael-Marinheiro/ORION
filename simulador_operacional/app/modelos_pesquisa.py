from django.db import models
from django.db.models import Q


class PesquisaMercado(models.Model):
    grupo = models.ForeignKey("app.Grupo", on_delete=models.CASCADE, related_name="pesquisas_mercado")
    rodada = models.ForeignKey("app.Rodada", on_delete=models.CASCADE, related_name="pesquisas_mercado")
    cidade = models.ForeignKey("app.Cidade", on_delete=models.PROTECT, related_name="pesquisas_mercado")
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    relatorio = models.JSONField()

    class Meta:
        db_table = "PESQUISAS_MERCADO"
        constraints = [
            models.UniqueConstraint(
                fields=("grupo", "rodada", "cidade"),
                name="uniq_pesquisa_mercado_grupo_rodada_cidade",
            ),
            models.CheckConstraint(check=Q(valor__gt=0), name="pesquisa_mercado_valor_positivo"),
        ]
