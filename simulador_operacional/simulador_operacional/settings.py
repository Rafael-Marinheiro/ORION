from pathlib import Path
from datetime import timedelta
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(os.environ.get("ENV_FILE", BASE_DIR / ".env"))

# Caminho do arquivo de roadmap para registrar feedback dos usuários
ROADMAP_FILE = BASE_DIR.parent / "docs" / "roadmap.md"

# Falta de variavel nao pode virar producao insegura por omissao: sem
# DJANGO_DEBUG a aplicacao assume producao, e sem chave ela recusa subir
# em vez de usar uma constante que esta publicada no repositorio.
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() in ("1", "true", "yes")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or ("inseguro-apenas-em-debug" if DEBUG else "")
if not SECRET_KEY:
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY e obrigatorio quando DJANGO_DEBUG nao esta ligado."
    )
ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if os.getenv("DJANGO_ALLOWED_HOSTS") else []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    'drf_yasg',
    'django_crontab',
    'app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # Logo apos o SecurityMiddleware, como a documentacao do WhiteNoise pede:
    # assim o redirecionamento para https acontece antes de servir arquivo.
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'simulador_operacional.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'app/templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'app.context_processors.trilho_rodada',
            ],
        },
    },
]

WSGI_APPLICATION = 'simulador_operacional.wsgi.application'

# O padrao continua SQLite: clone novo, `migrate`, `runserver` -- sem servico
# externo para quem so quer rodar o simulador na propria maquina.
#
# Em producao o SQLite nao serve. O RNF-02 pede 100 usuarios simultaneos, e o
# envio das decisoes se concentra nos minutos antes do prazo: o SQLite
# serializa escrita no arquivo inteiro e devolve "database is locked" a quem
# chegar junto. Com POSTGRES_HOST definido a aplicacao usa Postgres.
if os.getenv('POSTGRES_HOST'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('POSTGRES_DB', 'orion'),
            'USER': os.getenv('POSTGRES_USER', 'orion'),
            'PASSWORD': os.getenv('POSTGRES_PASSWORD', ''),
            'HOST': os.getenv('POSTGRES_HOST'),
            'PORT': os.getenv('POSTGRES_PORT', '5432'),
            # Reaproveita a conexao entre requisicoes: abrir conexao nova a cada
            # requisicao e caro quando a turma inteira submete ao mesmo tempo.
            'CONN_MAX_AGE': 60,
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# A trilha histórica em app/migrations contém ramificações que recriam tabelas.
# Para bancos novos, a aplicação usa a sequência consolidada e verificada.
MIGRATION_MODULES = {"app": "app.migrations_ci"}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    {'NAME': 'app.validators.LetterAndDigitPasswordValidator'},
]

AUTH_USER_MODEL = 'app.User'

AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

LANGUAGE_CODE = 'pt-br'

# Capital de grupo chega a sete digitos: sem separador de milhar o aluno le
# "1000000,00" e precisa contar zero no olho para saber a ordem de grandeza.
USE_THOUSAND_SEPARATOR = True
# Natal/RN, sede da fabrica (§9). Nao use America/Sao_Paulo: as duas estao em UTC-3 hoje,
# mas se o horario de verao voltar, Sao Paulo vai para UTC-2 no verao e o
# Nordeste continua em UTC-3.
TIME_ZONE = 'America/Fortaleza'
USE_I18N = True
# Continua gravando em UTC no banco; TIME_ZONE governa entrada e exibicao.
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [Path(__file__).resolve().parent.parent.parent / 'static']
# Sem STATIC_ROOT o collectstatic nem roda, e com DEBUG desligado o Django nao
# serve estatico (urls.py so monta a rota em debug): a aplicacao subia em
# producao sem CSS, sem JS e sem imagem. O WhiteNoise serve do proprio Gunicorn,
# sem depender de o proxy da frente estar configurado para isso.
STATIC_ROOT = Path(__file__).resolve().parent.parent / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    # Comprime (gzip + brotli) sem manifesto de hash. O projeto ja versiona o
    # cache pela query `?v=` nos links do base.html, e a variante com manifesto
    # derruba toda pagina com erro 500 se o collectstatic nao tiver rodado --
    # risco operacional maior do que o ganho de nome com hash.
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 3600
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
# Atras do Caddy quem termina o TLS e o proxy, entao toda requisicao chega em
# http. Sem este cabecalho o SECURE_SSL_REDIRECT acima redireciona para https
# indefinidamente e a aplicacao nao abre.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
# Django 4 exige a origem declarada para aceitar POST com cookie seguro. Sem
# isto, login e envio de decisoes respondem 403 em producao.
CSRF_TRUSTED_ORIGINS = [
    origem.strip()
    for origem in os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',')
    if origem.strip()
]

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'simulador_operacional_cache'
    }
}

CONN_MAX_AGE = 60

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'app.permissions.ProfessorWritePermission',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}

CRONJOBS = [
    # 11.1: "o fechamento ocorre automaticamente no momento exato do
    # prazo-limite". A submissao ja e barrada no instante exato --
    # `obter_rodada_ativa` filtra `fim__gt=agora` --, entao a janela do
    # cron nao decide quem entra. Ela decide quanto a turma espera pelo
    # resultado: cinco minutos de sala de aula parada viravam um minuto.
    ('*/1 * * * *', 'django.core.management.call_command', ['fechar_rodadas']),
    ('0 * * * *', 'django.core.management.call_command', ['enviar_lembretes']),
    ('*/1 * * * *', 'django.core.management.call_command', ['sortear_eventos_rodada']),
]

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'agendamentos': {
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'agendamentos.log'),
        },
    },
    'loggers': {
        'agendamentos': {
            'handlers': ['agendamentos'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Custom auth redirects
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'login'
