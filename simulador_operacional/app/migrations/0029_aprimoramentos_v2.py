"""Catalogo v2 dos aprimoramentos. Espelha app/migrations_ci/0024_projetosetorialgrupo_praca_and_more.

Tres mudancas, nenhuma destrutiva:
  - `setor` cresce de 16 para 32 caracteres. Sem isso "armazenagem_regional"
    (20) nao entra, e o Postgres recusa a gravacao.
  - `praca` da escopo de praca ao centro de armazenagem regional.
  - `ajuste_valorizacao` separa os pontos do programa de valorizacao dos
    pontos de treinamento na apuracao da satisfacao.

Nenhuma linha existente e reescrita: os codigos antigos continuam nas choices
e nos registros, e o campo novo nasce nulo ou zero.
"""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0028_financiamento"),
    ]

    operations = [
        migrations.AddField(
            model_name="projetosetorialgrupo",
            name="praca",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="projetos_setoriais",
                to="app.cidade",
            ),
        ),
        migrations.AddField(
            model_name="satisfacaorodadagrupo",
            name="ajuste_valorizacao",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.AlterField(
            model_name="projetosetorialgrupo",
            name="setor",
            field=models.CharField(
                choices=[
                    ("frete", "Frota ampliada"),
                    ("producao", "Linhas automatizadas"),
                    ("troca_rapida", "Ferramental de troca rápida"),
                    ("celula", "Célula de produção adicional"),
                    ("manutencao", "Manutenção preditiva"),
                    ("estantes", "Porta-paletes de alta densidade"),
                    ("baia_mp", "Baia de matérias-primas"),
                    ("inventario", "Inventário com rastreabilidade"),
                    ("consolidacao", "Terminal de consolidação"),
                    ("rotas", "Transportadora reserva"),
                    ("docas", "Docas de carga rápida"),
                    ("centro_treino", "Centro de treinamento"),
                    ("ergonomia", "Estações ergonômicas"),
                    ("reserva", "Reserva de operadores polivalentes"),
                    ("dosagem_inteligente", "Sistema de dosagem inteligente"),
                    ("armazenagem_regional", "Centro de armazenagem regional"),
                    ("valorizacao", "Programa de valorização profissional"),
                    ("capacitacao_tecnica", "Centro de capacitação técnica"),
                ],
                max_length=32,
            ),
        ),
    ]
