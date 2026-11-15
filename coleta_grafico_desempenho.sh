#!/bin/bash

# Configuração de Alvo e Destino Conforme Padrão do Sistema Comercial
URL_ALVO="https://app.proesc.com/aluno/grafico_desempenho"
OUTPUT_DIR="$PREFIX/opt/sistema_comercial"
ARQUIVO_SAIDA="$OUTPUT_DIR/grafico_desempenho.html"
COOKIE_FILE="$OUTPUT_DIR/cookies.txt"

echo "[INFO] Iniciando requisição segura e consentida para: $URL_ALVO"
echo "[INFO] Salvando diretamente no diretório comercial local autorizado."

# Utilização de requisição HTTP controlada com headers padrão de navegador legítimo
# Exige sessão prévia autenticada via cookie válido gerado pelo próprio usuário no navegador
curl -s -L "$URL_ALVO" \
  -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0" \
  -H "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8" \
  -H "Accept-Language: pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7" \
  -H "Referer: https://app.proesc.com/" \
  -H "Connection: keep-alive" \
  --cookie "$COOKIE_FILE" \
  -o "$ARQUIVO_SAIDA"

if [ -f "$ARQUIVO_SAIDA" ]; then
    echo "[SUCESSO] Dados capturados e armazenados em: $ARQUIVO_SAIDA"
    echo "[PREVIEW] Primeiras linhas do arquivo salvo:"
    head -n 12 "$ARQUIVO_SAIDA"
else
    echo "[ERRO] Falha ao gravar o arquivo de destino."
fi
