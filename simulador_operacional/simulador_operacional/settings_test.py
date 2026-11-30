"""Configuracao da suite.

Nada aqui muda o comportamento testado -- so tira do caminho o que custa
tempo sem provar nada.
"""

from .settings import *

# As migracoes nao sao exercitadas pela suite: o esquema sai direto dos
# modelos. Os arquivos de migracao continuam sendo verificados aplicando-os
# numa base real (`manage.py migrate`), que e onde eles de fato importam.
MIGRATION_MODULES = {'app': None}
# O cliente da suite usa HTTP em memória, inclusive com DEBUG desligado no CI.
SECURE_SSL_REDIRECT = False

# O PBKDF2 do Django faz 600 mil iteracoes DE PROPOSITO: e o que torna caro
# atacar um hash vazado. Em producao isso e a defesa; na suite e so tempo
# parado, porque nenhum teste prova a forca do hash -- eles provam regra de
# negocio. Com ~150 criacoes de usuario, quase todas em `setUp` e portanto
# repetidas a cada metodo, era o maior custo isolado da suite.
#
# NAO use este hasher em settings.py. Ele existe para a suite e so.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Log de teste nao e lido por ninguem e ainda assim e formatado e escrito.
import logging

logging.disable(logging.CRITICAL)
