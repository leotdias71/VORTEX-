#!/bin/bash
# Uso: ./yt_clipper_accelerator.sh <URL> <INICIO_HH:MM:SS> <FIM_HH:MM:SS> <VELOCIDADE_EX_2.0>

URL="$1"
START="$2"
END="$3"
SPEED="${4:-2.0}"

OUT_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$OUT_DIR"
OUTPUT_FILE="$OUT_DIR/clipe_corte_acelerado.mp4"

if [ -z "$URL" ] || [ -z "$START" ] || [ -z "$END" ]; then
    echo "Erro: Parâmetros ausentes."
    echo "Uso: $0 <URL> <INICIO> <FIM> [VELOCIDADE]"
    exit 1
fi

SETPTS=$(awk "BEGIN {print 1/$SPEED}")
ATEMPO=$SPEED

echo "[*] Fatiando de $START até $END com velocidade ${SPEED}x..."

yt-dlp -f "bestvideo[height<=720]+bestaudio/best" \
  --download-sections "*${START}-${END}" \
  --write-subs --sub-lang "pt,en" --embed-subs \
  --postprocessor-args "ffmpeg:-vf subtitles=%(filename)s:force_style='FontSize=18' -filter:v setpts=${SETPTS}*PTS -filter:a atempo=${ATEMPO}" \
  -o "$OUTPUT_FILE" \
  "$URL"

echo "[+] Clipe gerado com sucesso: $OUTPUT_FILE"
