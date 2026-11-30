#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/shizuku_contencao.log"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_SHIZUKU_BRIDGE_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"

if ! command -v rish >/dev/null 2>&1; then
  echo "[ERRO] Binario 'rish' nao encontrado em \$PATH. Instale o script 'rish' do Shizuku em \$PREFIX/bin/rish e ative o servico Shizuku." | tee -a "$LOG_FILE"
  exit 1
fi

# 1. VERIFICACAO DE SESSAO ADB LOCAL VIA SHIZUKU
echo "[1/4] Testando comunicacao com servico ADB/Shizuku:" | tee -a "$LOG_FILE"
rish -c "id" | tee -a "$LOG_FILE"

# 2. LIMPEZA GLOBAL DE CACHE DO SISTEMA (ALVO: 512 MB DE LIBERACAO)
echo "[2/4] Executando pm trim-caches no armazenamento interno:" | tee -a "$LOG_FILE"
rish -c "pm trim-caches 536870912" | tee -a "$LOG_FILE"

# 3. AUDITORIA DE SERVICOS DE ACESSIBILIDADE E ENCAMINHAMENTO DE PACOTES DE TERCEIROS
echo "[3/4] Listando servicos de acessibilidade ativos:" | tee -a "$LOG_FILE"
rish -c "settings get secure enabled_accessibility_services" | tee -a "$LOG_FILE"

echo "[4/4] Encerrando processos de aplicativos nao-sistema em segundo plano (exceto Termux, Shizuku e PCAPdroid):" | tee -a "$LOG_FILE"
for pkg in $(rish -c "pm list packages -3" | sed 's/package://'); do
  case "$pkg" in
    com.termux|moe.shizuku.privileged.api|com.emanuelef.remote_capture)
      continue
      ;;
    *)
      rish -c "am force-stop $pkg" 2>/dev/null || true
      echo "  -> force-stop: $pkg" | tee -a "$LOG_FILE"
      ;;
  esac
done

cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX+SHIZUKU",
  "timestamp": "$TIMESTAMP",
  "acoes_executadas": [
    "pm trim-caches 536870912",
    "auditoria enabled_accessibility_services",
    "am force-stop pacotes de terceiros nao essenciais"
  ],
  "log_referencia": "$LOG_FILE"
}
JSON

echo "[CONCLUIDO] Estado sincronizado em $DB_FILE" | tee -a "$LOG_FILE"
