#!/bin/bash
# Protocolo de Acesso Legítimo com Reaproveitamento de Sessão Autenticada
URL="https://app.proesc.com/aluno/grafico_desempenho"
COOKIE_FILE="$PREFIX/opt/sistema_comercial/cookies.txt"
OUTPUT="$PREFIX/opt/sistema_comercial/desempenho_autorizado.html"

if [ ! -f "$COOKIE_FILE" ]; then
    echo "[AVISO] Arquivo de sessão (cookies.txt) não encontrado. É necessário efetuar o login prévio autorizado."
    exit 1
fi

curl -s -L "$URL" \
  -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  --cookie "$COOKIE_FILE" \
  -o "$OUTPUT"

if [ -s "$OUTPUT" ]; then
    echo "[SUCESSO] Página de desempenho capturada legalmente sob a sessão do usuário."
else
    echo "[FALHA] Sessão expirada ou acesso negado. Renove os cookies de autenticação."
fi
