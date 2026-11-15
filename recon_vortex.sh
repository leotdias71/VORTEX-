#!/data/data/com.termux/files/usr/bin/bash
OUT_DIR="$PREFIX/opt/sistema_comercial/recon_logs"
mkdir -p "$OUT_DIR"
if [ -z "$1" ]; then
    echo "Uso: $0 <alvo_ip_ou_dominio>"
    exit 1
fi
TARGET="$1"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
REPORT="$OUT_DIR/recon_${TARGET}_${TIMESTAMP}.txt"
echo "=== INÍCIO RECONHECIMENTO - ALVO: $TARGET ===" | tee "$REPORT"
echo -e "\n[+] 1. CONSULTA WHOIS" | tee -a "$REPORT"
whois "$TARGET" 2>/dev/null | grep -E -i "netname|organization|org-name|country|cidr|inetnum" | tee -a "$REPORT"
echo -e "\n[+] 2. CONSULTA DNS" | tee -a "$REPORT"
dig "$TARGET" ANY +short | tee -a "$REPORT"
echo -e "\n[+] 3. CABEÇALHOS HTTP" | tee -a "$REPORT"
curl -s -I -L --max-time 5 "http://$TARGET" | tee -a "$REPORT"
echo -e "\n[+] 4. VARREDURA DE PORTAS (NMAP TOP 100)" | tee -a "$REPORT"
nmap -F -sV "$TARGET" | tee -a "$REPORT"
echo "=== RELATÓRIO SALVO EM: $REPORT ===" | tee -a "$REPORT"
