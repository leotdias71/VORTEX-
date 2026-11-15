#!/data/data/com.termux/files/usr/bin/bash
# === [VORTEX v4.1 - INITIALIZATION SCRIPT] ===
export VORTEX_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$VORTEX_DIR"
cat << 'JSON' > "$VORTEX_DIR/vortex_config.json"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "status": "ACTIVE_SYNC",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/"
}
JSON
echo "=== [VORTEX_SETUP: OK] ==="
