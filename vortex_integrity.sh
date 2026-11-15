#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$TARGET_DIR/vortex_db.json"
HASH_FILE="$TARGET_DIR/vortex_db.sha256"
if [ -f "$DB_FILE" ]; then
    sha256sum "$DB_FILE" > "$HASH_FILE"
    echo "🟢 [INTEGRIDADE SHA-256 REGISTRADA]"
fi
