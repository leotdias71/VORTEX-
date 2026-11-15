#!/data/data/com.termux/files/usr/bin/bash
if ! command -v cloudflared &> /dev/null; then
    pkg install -y wget
    wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64 -O cloudflared
    chmod +x cloudflared
    mv cloudflared $PREFIX/bin/
fi
cloudflared tunnel --url https://localhost:8443 --no-tls-verify
