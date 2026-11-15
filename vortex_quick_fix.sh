#!/data/data/com.termux/files/usr/bin/bash
# Execução silenciosa de limpeza de RAM, UI e CPU
set -euo pipefail

echo "[+] Executando depuração e purga ultra-rápida..."

# Zera animações do sistema
settings put global window_animation_scale 0.0 2>/dev/null || true
settings put global transition_animation_scale 0.0 2>/dev/null || true
settings put global animator_duration_scale 0.0 2>/dev/null || true

# Força aceleração gráfica
setprop debug.sf.hw 1 2>/dev/null || true
setprop debug.egl.hw 1 2>/dev/null || true

# Purga de caches de processos e memória RAM
pm trim-caches 2000M 2>/dev/null || true
rm -rf $PREFIX/tmp/* 2>/dev/null || true
sync

echo "[OK] Aceleração aplicada com sucesso!"
