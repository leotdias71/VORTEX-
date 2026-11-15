#!/usr/bin/env bash
# Path: $PREFIX/opt/sistema_comercial/vortex_boot_daemon.sh

if ! pgrep -f "vortex_bridge_daemon.py" > /dev/null; then
    echo "[+] A iniciar Vortex Bridge Daemon na porta 8888..."
    python3 $PREFIX/opt/sistema_comercial/vortex_bridge_daemon.py &
else
    echo "[✔] Vortex Bridge Daemon já se encontra em execução."
fi
