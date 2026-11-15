#!/data/data/com.termux/files/usr/bin/bash

LOG_FILE="$PREFIX/opt/sistema_comercial/relatorio_pe.log"

echo "=== [VORTEX v4.1 - AUDITORIA DE ESCALAÇÃO DE PRIVILÉGIOS (RED TEAM)] ===" > "$LOG_FILE"
echo "Data/Hora: $(date)" >> "$LOG_FILE"
echo "----------------------------------------------------" >> "$LOG_FILE"

# 1. Identificação de Contexto do Usuário e Kernel
echo "[+] USUÁRIO CORRENTE E GRUPOS:" >> "$LOG_FILE"
id >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

echo "[+] KERNEL E ARQUITETURA DO SISTEMA:" >> "$LOG_FILE"
uname -a >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# 2. Mapeamento de Binários SUID/SGID
echo "[+] AUDITORIA DE BINÁRIOS SUID (Set User ID):" >> "$LOG_FILE"
find / -perm -4000 -type f 2>/dev/null >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# 3. Enumeração de Linux Capabilities
echo "[+] AUDITORIA DE LINUX CAPABILITIES:" >> "$LOG_FILE"
if command -v getcap &> /dev/null; then
    getcap -r / 2>/dev/null >> "$LOG_FILE"
else
    echo "  [-] Utilitário getcap não encontrado no ambiente." >> "$LOG_FILE"
fi
echo "" >> "$LOG_FILE"

# 4. Verificação de Privilégios do Sudo
echo "[+] REGRAS DO SUDO PERMITIDAS (sudo -l):" >> "$LOG_FILE"
sudo -l 2>/dev/null >> "$LOG_FILE" || echo "  [-] Consulta ao sudo sem senha indisponível ou negada." >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# 5. Mapeamento de Diretórios Graváveis
echo "[+] DIRETÓRIOS GRAVÁVEIS FORA DA HOME:" >> "$LOG_FILE"
find / -maxdepth 3 -writable -type d 2>/dev/null | grep -v "$HOME" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

echo "[+] Varredura concluída. Log salvo em: $LOG_FILE"
