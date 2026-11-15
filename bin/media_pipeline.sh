#!/bin/bash
play -n synth 0.5 sin 1000 2>/dev/null
echo "=== [PROTOCOLO_APURACAO_AUDIO_TERMUX] ==="
INPUT_FILE="$1"
OUTPUT_FILE="${2:-$PREFIX/opt/sistema_comercial/data/audio_otimizado.wav}"
mkdir -p "$(dirname "$OUTPUT_FILE")"

if [ -f "$INPUT_FILE" ]; then
    ffmpeg -y -i "$INPUT_FILE" -ac 1 -ar 16000 -af "highpass=f=150, lowpass=f=3500" "$OUTPUT_FILE" -loglevel error
    echo "STATUS: Processamento concluído -> $OUTPUT_FILE"
else
    echo "ERRO: Arquivo de entrada $INPUT_FILE não encontrado."
fi
play -n synth 0.5 sin 1000 2>/dev/null
