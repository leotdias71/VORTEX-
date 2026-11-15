#!/usr/bin/env bash
set -euo pipefail
BASE_DIR="$PREFIX/opt/sistema_comercial"

echo "======================================================"
echo "=== [VORTEX v4.1 - PAINEL DE ESTADO DOS SERVIÇOS] ==="
echo "======================================================"

echo -n "[+] Daemon de Ponte (Porta 8888): "
if pgrep -f "vortex_bridge_daemon.py" > /dev/null; then
    PID=$(pgrep -f "vortex_bridge_daemon.py" | head -n 1)
    echo "EM EXECUÇÃO (PID: $PID)"
else
    echo "INATIVO"
fi

echo -n "[+] Monitor Zstd e SHA256: "
if pgrep -f "vortex_zstd_monitor.py" > /dev/null; then
    PID=$(pgrep -f "vortex_zstd_monitor.py" | head -n 1)
    echo "EM EXECUÇÃO (PID: $PID)"
else
    echo "INATIVO"
fi

echo -e "\n--- Métricas do Diretório ($BASE_DIR) ---"
TOTAL_FILES=$(find "$BASE_DIR" -type f | wc -l)
ZSTD_FILES=$(find "$BASE_DIR" -type f -name "*.zst" | wc -l)
DIR_SIZE=$(du -sh "$BASE_DIR" 2>/dev/null | cut -f1)

echo "Total de Ficheiros Persistidos: $TOTAL_FILES"
echo "Ficheiros Compactados (.zst):  $ZSTD_FILES"
echo "Espaço em Disco Utilizado:     $DIR_SIZE"
echo "======================================================"
