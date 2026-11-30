#!/data/data/com.termux/files/usr/bin/bash
set -e

VORTEX_DIR="$PREFIX/opt/sistema_comercial"
ENV_FILE="$VORTEX_DIR/.env_gemini"

echo "=== [APDVE :: AUTENTICACAO GEMINI CLI (FORMATO AQ / AIzaSy)] ==="
read -rp "Cole sua Chave de API e pressione Enter: " CLEAN_KEY

if [[ ! "$CLEAN_KEY" =~ ^(AQ\.|AIzaSy)[A-Za-z0-9._-]{20,}$ ]]; then
    echo "[ERRO] Formato invalido. Verifique se copiou apenas a chave."
    exit 1
fi

echo "export GEMINI_API_KEY=\"$CLEAN_KEY\"" > "$ENV_FILE"
chmod 600 "$ENV_FILE"

if ! grep -q "$ENV_FILE" "$HOME/.bashrc" 2>/dev/null; then
    echo "[ -f \"$ENV_FILE\" ] && source \"$ENV_FILE\"" >> "$HOME/.bashrc"
fi
source "$ENV_FILE"

TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
cat << JSON > "$VORTEX_DIR/cli_telemetry.json"
{
  "sistema": "Vortex v4.1",
  "modulo": "Gemini_CLI_Agent",
  "timestamp_utc": "$TIMESTAMP",
  "hardware": {
    "modelo": "$(getprop ro.product.model)",
    "android": "$(getprop ro.build.version.release)",
    "ram_livre": "$(free -h | awk '/Mem:/ {print $4}')",
    "armazenamento_livre": "$(df -h "$PREFIX" | awk 'NR==2 {print $4}')"
  },
  "status": "OPERACIONAL"
}
JSON

echo "[OK] Chave AQ/AIzaSy validada com sucesso e telemetria gravada em $VORTEX_DIR/cli_telemetry.json"
play -n synth 0.2 sin 1200 2>/dev/null || true
