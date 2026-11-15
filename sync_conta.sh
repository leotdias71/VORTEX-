#!/data/data/com.termux/files/usr/bin/bash
DIR="$PREFIX/opt/sistema_comercial"
OUT="$DIR/bridge_payload.txt"

echo "=== [VORTEX v4.1 - SNAPSHOT DE SINCRONIZAÇÃO CRUZADA] ===" > "$OUT"
echo "DATA_SYNC: $(date '+%Y-%m-%d %H:%M:%S')" >> "$OUT"
echo "DIRETORIO: $DIR" >> "$OUT"
echo "--- ARQUIVOS ATIVOS ---" >> "$OUT"
ls -la "$DIR" >> "$OUT"

if [ -f "$DIR/vortex_db.json" ]; then
    echo "--- ESTADO VORTEX_DB.JSON ---" >> "$OUT"
    cat "$DIR/vortex_db.json" >> "$OUT"
fi

if command -v termux-clipboard-set >/dev/null 2>&1; then
    cat "$OUT" | termux-clipboard-set
    echo "[OK] Snapshot copiado para a área de transferência. Cole na nova conta do Gemini."
else
    echo "[OK] Snapshot salvo em $OUT (Instale 'termux-api' para cópia automática)."
fi
