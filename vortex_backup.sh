#!/usr/bin/env bash
# Path: $PREFIX/opt/sistema_comercial/vortex_backup.sh

set -euo pipefail
BASE_DIR="$PREFIX/opt/sistema_comercial"
BACKUP_DIR="$BASE_DIR/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ZST_FILE="$BACKUP_DIR/vortex_backup_$TIMESTAMP.tar.zst"
HASH_FILE="$ZST_FILE.sha256"

echo "=== [VORTEX v4.1 - BACKUP OTIMIZADO VIA PIPE DIRECTO] ==="

mkdir -p "$BACKUP_DIR"

echo "[+] A compactar em stream direta (tar + zstd nivel 9)..."
tar -cf - -C "$BASE_DIR" --exclude="backups" . | zstd -9 -o "$ZST_FILE"

echo "[+] A gerar assinatura de integridade SHA256..."
sha256sum "$ZST_FILE" > "$HASH_FILE"

echo "[✔] Backup de seguranca concluido com sucesso!"
echo "    - Ficheiro: $ZST_FILE"
echo "    - Hash:     $(cat "$HASH_FILE")"
