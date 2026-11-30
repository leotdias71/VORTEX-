#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/mapa_caminhos.log"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_MAPA_CAMINHOS_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"
echo "Explicacao: Verifica existencia, leitura (r), escrita (w) e execucao (x) nos caminhos principais do sistema." | tee -a "$LOG_FILE"

CAMINHOS=(
  "$PREFIX"
  "$PREFIX/bin"
  "$BASE_DIR"
  "$HOME"
  "/proc"
  "/proc/net/tcp"
  "/sdcard/Download"
  "/data/local/tmp"
)

VERIFICADOS=0
for p in "${CAMINHOS[@]}"; do
  VERIFICADOS=$((VERIFICADOS + 1))
  EXISTE="NAO"; [ -e "$p" ] && EXISTE="SIM"
  R="N"; [ -r "$p" ] && R="S"
  W="N"; [ -w "$p" ] && W="S"
  X="N"; [ -x "$p" ] && X="S"
  echo "  [$VERIFICADOS] $p -> Existe:$EXISTE | Ler(r):$R | Escrever(w):$W | Executar/Acessar(x):$X" | tee -a "$LOG_FILE"
done

cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "mapa_caminhos_vortex",
  "timestamp": "$TIMESTAMP",
  "caminhos_verificados": $VERIFICADOS,
  "log_referencia": "$LOG_FILE"
}
JSON

echo "Concluido: $VERIFICADOS caminhos inspecionados. Log salvo em $LOG_FILE" | tee -a "$LOG_FILE"
