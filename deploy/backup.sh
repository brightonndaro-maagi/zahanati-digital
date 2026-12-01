#!/bin/sh
# Daily backup of the database and the encrypted files (run from the project folder, e.g. cron: 30 2 * * * /srv/zahanati/deploy/backup.sh)
# Keep FILE_ENCRYPTION_KEYS somewhere else: a backup without the key cannot be read, the key without the backup is useless.
set -eu
DEST="${BACKUP_DIR:-/var/backups/zahanati}"
KEEP_DAYS="${BACKUP_KEEP_DAYS:-14}"
STAMP="$(date +%Y%m%d-%H%M)"
mkdir -p "$DEST"
docker compose exec -T db pg_dump -U zahanati -Fc zahanati > "$DEST/db-$STAMP.dump"
docker compose run --rm -T --no-deps -v "$DEST:/backup" --entrypoint sh api -c "tar czf /backup/files-$STAMP.tgz -C /data ." 
find "$DEST" -type f -mtime +"$KEEP_DAYS" -delete
echo "Backup written to $DEST ($STAMP)"
