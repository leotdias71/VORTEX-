#!/bin/bash
BASE_DIR="$PREFIX/opt/sistema_comercial"
RAW_DIR="$BASE_DIR/vortex_buffers/raw"
FILTERED_DIR="$BASE_DIR/vortex_buffers/filtered"

echo "=== [PROTOCOLO_VORTEX_TERMUX_INITIALIZATION] ==="
play -n synth 0.2 sin 800 2>/dev/null || true

for file in "$RAW_DIR"/*; do
    [ -e "$file" ] || continue
    if [ -s "$file" ]; then
        mv "$file" "$FILTERED_DIR/"
        echo "[VORTEX_SUCCESS] Movido: $(basename "$file")"
    else
        rm -f "$file"
        echo "[VORTEX_DISCARD] Removido arquivo vazio: $file"
    fi
done

play -n synth 0.2 sin 1200 2>/dev/null || true
echo "=== [PROTOCOLO_VORTEX_TERMUX_COMPLETE] ==="
