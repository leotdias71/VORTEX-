#!/bin/bash
BASE_DIR="$PREFIX/opt/sistema_comercial"
BIN_DIR="$BASE_DIR/bin"
LOG_DIR="$BASE_DIR/logs"
HASH_FILE="$BASE_DIR/config/aostj_hashes.sha256"
LOG_FILE="$LOG_DIR/aostj_security.log"

mkdir -p "$LOG_DIR" "$BASE_DIR/config"

echo "[AOSTJ] $(date '+%Y-%m-%d %H:%M:%S') - Iniciando auditoria de segurança..." >> "$LOG_FILE"

# 1. Correção estrita de permissões de diretórios e binários
find "$BASE_DIR" -type d -exec chmod 755 {} +
find "$BIN_DIR" -type f -exec chmod 755 {} +

# 2. Geração de base de checksum inicial se não existir
if [ ! -f "$HASH_FILE" ]; then
    echo "[AOSTJ] Gerando base inicial de checksums SHA-256..." >> "$LOG_FILE"
    sha256sum "$BIN_DIR"/* > "$HASH_FILE" 2>/dev/null
    echo "[AOSTJ] Base criada em $HASH_FILE" >> "$LOG_FILE"
    exit 0
fi

# 3. Verificação de integridade dos executáveis
CHECK_RESULT=$(sha256sum -c "$HASH_FILE" 2>&1)
if echo "$CHECK_RESULT" | grep -qE "FAILED|FAILED open"; then
    echo "=== [ALERTA DE VIOLAÇÃO AOSTJ] ===" >> "$LOG_FILE"
    echo "$CHECK_RESULT" | grep "FAILED" >> "$LOG_FILE"
    echo "Status: COMPROMETIMENTO DE INTEGRIDADE DETECTADO" >> "$LOG_FILE"
else
    echo "[AOSTJ] Integridade validada. Todos os checksums conferem." >> "$LOG_FILE"
fi
