#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
PERSIST_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$PERSIST_DIR"
cat << EOT > "$PERSIST_DIR/vortex_state.json"
{
  "timestamp": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "dispositivo": "Xiaomi Redmi A3x",
  "arquitetura": "Vortex v4.1",
  "status": "SISTEMA OTIMIZADO E OPERACIONAL"
}
EOT
echo "=== ESTADO REGISTRADO EM vortex_state.json ==="
