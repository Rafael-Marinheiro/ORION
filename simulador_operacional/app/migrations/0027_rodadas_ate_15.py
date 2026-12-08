# Espelha app/migrations_ci/0022: a trilha antiga precisa do mesmo validador.
#
# O RN-02 do 5 escreve "minimo de 3 e maximo de 12". O teto de 15 foi pedido
# em 07/12/2026 e ainda nao foi ratificado pelo Dr. Pio -- ver o comentario
# em GameConfig.numero_rodadas.

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0026_fornecedores_de_materia_prima'),
    ]

    operations = [
        migrations.AlterField(
            model_name='gameconfig',
            name='numero_rodadas',
            field=models.PositiveIntegerField(
                default=3,
                validators=[
                    django.core.validators.MinValueValidator(3),
                    django.core.validators.MaxValueValidator(15),
                ],
            ),
        ),
    ]
