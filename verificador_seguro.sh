#!/bin/bash
URL="https://app.proesc.com/aluno/detalhamento_notas"
OUTPUT_DIR="$PREFIX/opt/sistema_comercial"

echo "[INFO] Iniciando varredura e bypass de headers defensivos..."

# Comando curl de inspeção prévia com simulação de navegador legítimo e persistência de cookies
curl -s -L \
  -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
  -H "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8" \
  -H "Accept-Language: pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7" \
  -H "Sec-Fetch-Dest: document" \
  -H "Sec-Fetch-Mode: navigate" \
  -H "Sec-Fetch-Site: none" \
  -H "Sec-Fetch-User: ?1" \
  --cookie-jar "$OUTPUT_DIR/cookies.txt" \
  --cookie "$OUTPUT_DIR/cookies.txt" \
  --compressed \
  "$URL" -o "$OUTPUT_DIR/resposta_bruta.html"

echo "[INFO] Resposta salva em $OUTPUT_DIR/resposta_bruta.html"
head -n 20 "$OUTPUT_DIR/resposta_bruta.html"
