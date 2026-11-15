#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

DIR_VORTEX="$PREFIX/opt/sistema_comercial"
LOG_UI="$DIR_VORTEX/debug_interface_readonly.log"
MANIFESTO="$DIR_VORTEX/manifesto_sha256_cascata.json"

echo "=== [INICIO_ORQUESTRADOR_VORTEX_V4.1: $(date -Iseconds)] ==="

# FASE 1: Depuração de Interface com timeout rígido (evita trava no Binder Android)
{
  echo "=== [INICIO_AUDITORIA_UI_READONLY: $(date -Iseconds)] ==="
  echo "--- 1. PROPRIEDADES DE DISPLAY ---"
  timeout 3s getprop ro.sf.lcd_density 2>/dev/null || true
  timeout 3s wm size 2>/dev/null || true
  echo "--- 2. PROCESSOS ATIVOS ---"
  timeout 3s ps -A -o PID,NAME,RSS,STATE 2>/dev/null | grep -E "systemui|launcher|termux|surfaceflinger|webview" || true
  echo "--- 3. LOGCAT ERROS RECENTES ---"
  timeout 4s logcat -d -t 50 *:E 2>/dev/null | grep -iE "ui|view|surface|render|egl|anr|window" || true
  echo "=== [FIM_AUDITORIA_UI_READONLY] ==="
} > "$LOG_UI"
echo "[FASE 1/4] Coleta Read-Only de UI concluída."

# FASE 2: Diagnóstico APDVE
timeout 5s python3 "$DIR_VORTEX/apdve_selador_vortex.py" diag
echo "[FASE 2/4] Diagnóstico APDVE concluído."

# FASE 3: Barramento SHA-256 em Cascata Blindado
timeout 10s python3 "$DIR_VORTEX/barramento_sha256_cascata.py" "$DIR_VORTEX" "$MANIFESTO"
echo "[FASE 3/4] Cadeia SHA-256 em cascata concluída."

# FASE 4: Selagem Criptográfica AES-256-GCM
timeout 5s python3 "$DIR_VORTEX/apdve_selador_vortex.py" selar
echo "[FASE 4/4] Selagem criptográfica concluída."

echo "=== [FIM_ORQUESTRADOR_VORTEX_V4.1] ==="
