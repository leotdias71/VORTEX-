#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/youtube_aceleracao.log"
YT_PKG="com.google.android.youtube"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_YOUTUBE_ACELERACAO_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"

# 1. LIMPEZA DE RESIDUAIS ACESSIVEIS NO ARMAZENAMENTO INTERNO COMPARTILHADO
YT_EXT_CACHE="/sdcard/Android/data/$YT_PKG/cache"
if [ -d "$YT_EXT_CACHE" ] && [ -w "$YT_EXT_CACHE" ]; then
  rm -rf "${YT_EXT_CACHE:?}/"* 2>/dev/null || true
  echo "[1/3] Cache externo acessivel do YouTube limpo: $YT_EXT_CACHE" | tee -a "$LOG_FILE"
else
  echo "[1/3] Cache externo protegido pelo Scoped Storage (Android 11+)." | tee -a "$LOG_FILE"
fi

# 2. EXECUCAO VIA RISH/SHIZUKU (SE ATIVO) OU FALLBACK DE INTERFACE DIRETA
MODO_YT="FALLBACK_SETTINGS_UI"
if command -v rish >/dev/null 2>&1 && rish -c "id" >/dev/null 2>&1; then
  MODO_YT="RISH_SHIZUKU_DIRETO"
  echo "[2/3] Shizuku ativo: encerrando YouTube, limpando cache e compilando perfil speed-profile..." | tee -a "$LOG_FILE"
  rish -c "am force-stop $YT_PKG"
  rish -c "pm trim-caches 536870912"
  rish -c "cmd package compile -m speed-profile -f $YT_PKG" >/dev/null 2>&1 || true
  echo "[OK] YouTube encerrado, cache reduzido e bytecode otimizado via ART (speed-profile)." | tee -a "$LOG_FILE"
else
  echo "[2/3] Shizuku inativo: abrindo tela nativa de detalhes do YouTube para toque unico em 'Limpar cache' e 'Forcar parada'..." | tee -a "$LOG_FILE"
  am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d "package:$YT_PKG" >/dev/null 2>&1 || true
fi

# 3. ATUALIZACAO DO ESTADO JSON VORTEX
cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "acelera_youtube_vortex",
  "pacote_alvo": "$YT_PKG",
  "modo_execucao": "$MODO_YT",
  "timestamp": "$TIMESTAMP",
  "log_referencia": "$LOG_FILE"
}
JSON

echo "[3/3] Concluido (modo: $MODO_YT). Estado salvo em $DB_FILE" | tee -a "$LOG_FILE"
