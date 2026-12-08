#!/usr/bin/env bash
# Backup noturno do ORION: dump do Postgres + volume de media + .env.prod cifrado.
#
# Cron (como root, via `bash` e nao direto -- o ARPI perdeu 36 noites seguidas
# quando este arquivo saiu de um checkout sem o bit de execucao):
#   10 3 * * * RCLONE_CONFIG=/root/.config/rclone/rclone.conf bash /opt/orion/deploy/vps/run-backup-cron.sh >> /var/log/orion-backup.log 2>&1
#
# 03:10 e nao 03:00: o backup do ARPI roda as 03:00 no mesmo disco e no mesmo
# link de saida, e dois pg_dump simultaneos so disputam IO.
#
# A passphrase do .env.prod vem de /root/.arpi-backup-secrets, fora do arquivo
# que ela protege -- cifrar o env com uma chave guardada dentro dele nao
# protege de nada, porque a chave se perde junto com o arquivo.
#
# Usa `rclone copy` de arquivo em arquivo, nunca `rclone sync`: a credencial de
# backup nao tem s3:ListBucket, e o sync precisa listar o destino (e o que faz
# o passo de storage do ARPI falhar toda noite desde que foi criado).
set -euo pipefail
cd /opt/orion

ENV_PROD="deploy/vps/.env.prod"
SECRETS="/root/.arpi-backup-secrets"
BACKUP_DIR="./backups"
RETENTION_DAYS=14
REMOTE="s3backup:arpi-imob-prod/backups/orion"

[ -f "$ENV_PROD" ] || { echo "faltando $ENV_PROD"; exit 1; }

log() { echo "[orion-backup $(date -u +%H:%M:%SZ)] $*"; }
fail() { echo "[orion-backup ERRO] $*" >&2; exit 1; }

mkdir -p "$BACKUP_DIR"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
DB_FILE="$BACKUP_DIR/orion-db-$STAMP.dump"
MEDIA_FILE="$BACKUP_DIR/orion-media-$STAMP.tar.gz"
ENV_FILE_GPG="$BACKUP_DIR/orion-env-$STAMP.gpg"

DB_NAME="$(grep -E '^POSTGRES_DB=' "$ENV_PROD" | cut -d= -f2-)"
DB_USER="$(grep -E '^POSTGRES_USER=' "$ENV_PROD" | cut -d= -f2-)"

# -Fc (custom) em vez de SQL puro: permite restauracao seletiva e --clean.
log "Gerando dump de '$DB_NAME'..."
docker compose -p orion exec -T postgres \
    pg_dump -U "$DB_USER" -d "$DB_NAME" -Fc --no-owner > "$DB_FILE" \
    || fail "pg_dump falhou. Nenhum backup gerado."

# Um dump truncado so aparece na hora do desastre. pg_restore --list le o
# indice do arquivo e falha agora se ele estiver incompleto.
log "Conferindo integridade do dump..."
docker run --rm -v "$(pwd)/$BACKUP_DIR":/backup:ro postgres:16 \
    pg_restore --list "/backup/$(basename "$DB_FILE")" > /dev/null \
    || fail "Dump gerado esta corrompido ou incompleto: $DB_FILE"

# Antes do media de proposito: banco e segredos importam mais que arquivos, e o
# passo de media pode falhar sem derrubar essa garantia.
if [ -f "$SECRETS" ]; then
    # shellcheck disable=SC1090
    . "$SECRETS"
fi
if [ -n "${ENV_BACKUP_PASSPHRASE:-}" ]; then
    log "Cifrando $ENV_PROD..."
    gpg --batch --yes --pinentry-mode loopback --passphrase "$ENV_BACKUP_PASSPHRASE" \
        --symmetric --cipher-algo AES256 -o "$ENV_FILE_GPG" "$ENV_PROD" \
        || fail "Falha ao cifrar $ENV_PROD."
else
    log "AVISO: ENV_BACKUP_PASSPHRASE ausente - $ENV_PROD NAO entrou neste backup."
    log "AVISO: sem ele, reconstruir o servidor perde os segredos de producao."
fi

if docker run --rm -v orion_media:/data:ro -v "$(pwd)/$BACKUP_DIR":/backup alpine \
    tar czf "/backup/$(basename "$MEDIA_FILE")" -C /data .
then
    MEDIA_SIZE="$(du -h "$MEDIA_FILE" | cut -f1)"
else
    log "AVISO: falha ao arquivar o volume de media - banco e env ja estao seguros."
    MEDIA_SIZE="falhou"
fi

log "OK: banco $(du -h "$DB_FILE" | cut -f1), media $MEDIA_SIZE"

log "Enviando para $REMOTE..."
rclone copy "$DB_FILE" "$REMOTE" || fail "Envio do dump falhou."
[ -f "$ENV_FILE_GPG" ] && { rclone copy "$ENV_FILE_GPG" "$REMOTE" || fail "Envio do env cifrado falhou."; }
[ -f "$MEDIA_FILE" ] && { rclone copy "$MEDIA_FILE" "$REMOTE" || log "AVISO: envio do media falhou."; }
log "Envio remoto concluido."

# Retencao: so o que passou da janela, e so os arquivos deste backup.
log "Removendo backups locais com mais de $RETENTION_DAYS dias..."
find "$BACKUP_DIR" -name 'orion-*' -type f -mtime +"$RETENTION_DAYS" -print -delete

log "Backup concluido."
