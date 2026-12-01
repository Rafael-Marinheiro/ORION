from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("app", "0017_modulos_piloto")]

    operations = [
        migrations.AddField(
            model_name="distribuicao",
            name="estoque_local",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="distribuicao",
            name="lotes_pereciveis",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
