#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"

echo "=== [VORTEX v4.1 - LIMPEZA E RECUPERAÇÃO DE ESPAÇO] ==="

# 1. Remover backups incompletos e temporarios
rm -rf "$BASE_DIR/backups"/*
rm -f "$BASE_DIR"/*.tmp
rm -f "$BASE_DIR"/*.tar

# 2. Limpar cache do gerenciador de pacotes e caches do Python
pkg clean || true
find "$BASE_DIR" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

echo "[✔] Limpeza concluida com sucesso!"
df -h "$PREFIX"
