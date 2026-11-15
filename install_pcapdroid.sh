#!/data/data/com.termux/files/usr/bin/bash
DEST_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$DEST_DIR"
APK_OUTPUT="$DEST_DIR/PCAPdroid_latest.apk"

echo "[i] Buscando versão mais recente do PCAPdroid..."
DOWNLOAD_URL=$(curl -s https://api.github.com/repos/emanuele-f/PCAPdroid/releases/latest | jq -r '.assets[] | select(.name | endswith(".apk")) | .browser_download_url' | head -n 1)

if [ -z "$DOWNLOAD_URL" ] || [ "$DOWNLOAD_URL" == "null" ]; then
    echo "[-] Erro ao obter a URL do APK. Verifique a conexão."
    exit 1
fi

echo "[+] Baixando APK..."
curl -L -o "$APK_OUTPUT" "$DOWNLOAD_URL"

if [ -f "$APK_OUTPUT" ]; then
    echo "[+] Download concluído: $APK_OUTPUT"
    termux-open "$APK_OUTPUT"
else
    echo "[-] Falha no download do APK."
    exit 1
fi
