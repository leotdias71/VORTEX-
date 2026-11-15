#!/bin/bash
URL="https://app.proesc.com/aluno/detalhamento_notas"
OUTPUT_DIR="$PREFIX/opt/sistema_comercial"

echo "[INFO] Executando requisição direta e controlada para o alvo..."

curl -s -L "$URL" \
  -H "User-Agent: Mozilla/5.0 (Android; Mobile; rv:120.0) Gecko/120.0 Firefox/120.0" \
  -H "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8" \
  -H "Accept-Language: pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7" \
  -H "Referer: https://app.proesc.com/" \
  -H "Sec-Fetch-Dest: document" \
  -H "Sec-Fetch-Mode: navigate" \
  -H "Sec-Fetch-Site: same-origin" \
  --cookie-jar "$OUTPUT_DIR/cookies.txt" \
  --cookie "$OUTPUT_DIR/cookies.txt" \
  -o "$OUTPUT_DIR/detalhamento_notas.html"

echo "[SUCESSO] Arquivo gravado em $OUTPUT_DIR/detalhamento_notas.html"
head -n 15 "$OUTPUT_DIR/detalhamento_notas.html"
