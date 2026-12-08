"""Linha propria para a parcela de financiamento no DRE.

Espelha app/migrations_ci/0025_consolidadorodadagrupo_custo_financiamento.

Sem este campo a parcela cobrada no fechamento entrava em `custos_totais`
sem aparecer em nenhuma linha do DRE, e `conferir_dre` passava a devolver a
diferenca: um relatorio didatico que nao fecha ensina a desconfiar dele.
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0029_aprimoramentos_v2"),
    ]

    operations = [
        migrations.AddField(
            model_name="consolidadorodadagrupo",
            name="custo_financiamento",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=12),
        ),
    ]
