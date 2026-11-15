#!/data/data/com.termux/files/usr/bin/bash
# Vortex v4.1 - Watchdog & Buffer Protection
echo "=== [VORTEX_GUARD: INICIANDO VARREDURA DE SEGURANÇA] ==="
pkill -9 -f "yes" 2>/dev/null
pkill -9 -f "inf_loop" 2>/dev/null
rm -f $PREFIX/var/lib/dpkg/lock* 2>/dev/null
rm -f $PREFIX/var/cache/apt/archives/lock 2>/dev/null
echo "[VORTEX_GUARD] Buffer limpo e travas removidas com sucesso."
