#!/bin/bash
DIR="$PREFIX/opt/sistema_comercial/states"
echo "[VORTEX DAEMON] Monitorando nós SSN em: $DIR"

if [ ! -d "$DIR" ]; then
    echo "[ERRO] Diretório $DIR não existe."
    exit 1
fi

for file in "$DIR"/ssn_*.json; do
    if [ -f "$file" ]; then
        echo "----------------------------------------"
        echo "Auditando Arquivo: $(basename "$file")"
        cat "$file" | jq . 2>/dev/null || cat "$file"
    fi
done
