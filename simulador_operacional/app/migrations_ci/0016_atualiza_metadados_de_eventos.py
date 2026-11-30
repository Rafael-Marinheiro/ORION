from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0015_fornecedores_de_materia_prima"),
    ]

    operations = [
        migrations.AlterField(
            model_name="evento",
            name="efeito_estado",
            field=models.CharField(
                blank=True,
                choices=[
                    ("atraso_mp", "Atraso de Materia-Prima"),
                    ("retencao_entrega", "Retencao de Entregas"),
                    ("bloqueio_producao", "Bloqueio de Producao"),
                    ("quebra_estoque", "Quebra de Estoque"),
                    ("afastamento_equipe", "Afastamento da Equipe"),
                ],
                max_length=30,
            ),
        ),
        migrations.AlterField(
            model_name="evento",
            name="modo_aplicacao",
            field=models.CharField(
                choices=[
                    ("percentual", "Percentual"),
                    ("absoluto", "Valor absoluto"),
                    ("estado", "Estado"),
                    ("decisao", "Decisao da equipe"),
                ],
                default="percentual",
                max_length=20,
            ),
        ),
        migrations.AlterField(
            model_name="gameconfig",
            name="eventos_estendidos",
            field=models.BooleanField(
                default=False, verbose_name="Sortear também o pool estendido"
            ),
        ),
    ]
