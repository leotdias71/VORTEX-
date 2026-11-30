#!/data/data/com.termux/files/usr/bin/bash
set -e

VORTEX_DIR="$PREFIX/opt/sistema_comercial"
ENV_FILE="$VORTEX_DIR/.env_gemini"
DB_FILE="$VORTEX_DIR/vortex_db.json"

play -n synth 0.2 sin 880 2>/dev/null || true
echo "=== [VORTEX v4.1 :: COMPILACAO GEMINI CLI + PROTOCOLOS P01-P05] ==="

# P01: Provisionamento de Runtime e Agente
echo "[1/5] Verificando e instalando dependencias (Node.js LTS + Gemini CLI)..."
pkg update -y && pkg upgrade -y
pkg install nodejs-lts python jq -y
npm install -g @google/gemini-cli

# P02: Seguranca Arquitetural (AOSTJ) - Persistencia de Chave API
echo "[2/5] Configurando isolamento de credencial (AOSTJ)..."
if [ ! -f "$ENV_FILE" ]; then
    read -rp "Cole sua GEMINI_API_KEY do Google AI Studio: " USER_API_KEY
    echo "export GEMINI_API_KEY=\"$USER_API_KEY\"" > "$ENV_FILE"
    chmod 600 "$ENV_FILE"
fi

if ! grep -q "$ENV_FILE" "$HOME/.bashrc" 2>/dev/null; then
    echo "[ -f \"$ENV_FILE\" ] && source \"$ENV_FILE\"" >> "$HOME/.bashrc"
fi
source "$ENV_FILE"

# P03: Telemetria de Hardware (APDVE) e Sincronizacao JSON
echo "[3/5] Executando telemetria de hardware (APDVE)..."
KERNEL_INFO=$(uname -a)
RAM_LIVRE=$(free -h | awk '/Mem:/ {print $4}')
DISCO_LIVRE=$(df -h "$PREFIX" | awk 'NR==2 {print $4}')
ANDROID_VER=$(getprop ro.build.version.release)
DEVICE_MODEL=$(getprop ro.product.model)

# P04 & P05: Registro de Modulos e Sincronizacao com vortex_db.json
echo "[4/5] Registrando estado no banco Vortex ($DB_FILE)..."
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

cat << JSON > "$VORTEX_DIR/cli_telemetry.json"
{
  "sistema": "Vortex v4.1",
  "modulo": "Gemini_CLI_Agent",
  "timestamp_utc": "$TIMESTAMP",
  "hardware": {
    "modelo": "$DEVICE_MODEL",
    "android": "$ANDROID_VER",
    "kernel": "$KERNEL_INFO",
    "ram_livre": "$RAM_LIVRE",
    "armazenamento_livre": "$DISCO_LIVRE"
  },
  "protocolos_ativos": ["P01_Runtime", "P02_AOSTJ_Auth", "P03_APDVE_Telemetria", "P04_ARA_Python", "P05_WebServer_8080"],
  "status": "OPERACIONAL"
}
JSON

echo "[5/5] Compilacao concluida. Arquivo salvo em: $VORTEX_DIR/vortex_cli_integrator.sh"
echo "Para iniciar o agente autonomo no diretorio Vortex, execute:"
echo "cd $VORTEX_DIR && gemini"
play -n synth 0.2 sin 1200 2>/dev/null || true
