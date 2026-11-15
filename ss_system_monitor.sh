#!/bin/bash
# Pipeline de Auditoria de Sockets e Recursos - Vortex v4.1

LOG_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$LOG_DIR"

echo "=== [1. ESTATÍSTICAS GLOBAIS DE SOCKETS (SS)] ==="
ss -s

echo -e "\n=== [2. CONEXÕES TCP ATIVAS (INGESTÃO DE MÍDIA)] ==="
ss -tna state established

echo -e "\n=== [3. ALOCAÇÃO DE MEMÓRIA E RECURSOS] ==="
free -h
top -b -n 1 | head -n 12

echo -e "\n=== [4. VALIDAÇÃO DE INTEGRIDADE DOS BINÁRIOS] ==="
for cmd in yt-dlp ffmpeg rustc python; do
    if command -v $cmd >/dev/null 2>&1; then
        echo " [+] $cmd: OPERACIONAL ($(which $cmd))"
    else
        echo " [-] $cmd: AUSENTE"
    fi
done
