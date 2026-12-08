#!/bin/sh
set -e
cd /app/simulador_operacional
python manage.py migrate --noinput
# Catalogo do 6, 7, 8 e 9 (produtos, materias-primas, eventos e pracas).
# Idempotente: numa base que ja tem dados, so atualiza o que mudou.
#
# Sem isto, um clone novo sobe com o banco vazio -- sem produto, sem praca
# e sem evento -- e nao da para verificar nada na tela.
python manage.py seed_dados_base
# Com DJANGO_DEBUG desligado o Django nao serve estatico: quem serve e o
# WhiteNoise, e ele le de STATIC_ROOT. Sem este passo a aplicacao sobe sem
# CSS, sem JS e sem imagem.
python manage.py collectstatic --noinput --clear
# Um worker so serializa a turma inteira numa fila. O teto de CPU do compose
# e 2.0, e a regra usual (2 x nucleos + 1) daria 5; 3 deixa folga para o ARPI,
# que divide a mesma maquina.
exec gunicorn simulador_operacional.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-3}" \
    --timeout "${GUNICORN_TIMEOUT:-120}" \
    --access-logfile - \
    --error-logfile -
