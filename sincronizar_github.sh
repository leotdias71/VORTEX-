#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

TARGET_DIR="$PREFIX/opt/sistema_comercial"
REPO_URL="git@github.com:leotdias71/VORTEX-.git"
BRANCH="main"

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}   VORTEX v4.1 - PIPELINE DE SINCRONIZAÇÃO GITHUB   ${NC}"
echo -e "${CYAN}====================================================${NC}"

cd "$TARGET_DIR" || exit 1

if [ ! -d ".git" ]; then
    echo -e "${CYAN}[1/5] Inicializando repositório Git local...${NC}"
    git init -q
    git branch -M "$BRANCH"
    git remote add origin "$REPO_URL" 2>/dev/null
else
    echo -e "${GREEN}[1/5] Repositório Git local já configurado.${NC}"
fi

git config user.name "Leonardo Teodoro Dias" 2>/dev/null
git config user.email "leotdias71@gmail.com" 2>/dev/null

echo -e "${CYAN}[2/5] Testando autenticação por chave SSH com o GitHub...${NC}"
ssh -T -o StrictHostKeyChecking=no git@github.com 2>&1 | grep -q "successfully authenticated"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}  • Autenticação SSH confirmada com sucesso.${NC}"
else
    echo -e "${YELLOW}  • Nota: Verifique se a chave SSH local está carregada no agente ou no GitHub.${NC}"
fi

echo -e "${CYAN}[3/5] Indexando arquivos e gerando snapshot de código...${NC}"
git add .

TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")
COMMIT_MSG="Vortex v4.1 Sync: Auto-commit [$TIMESTAMP] - Agentes ARA/AOSTJ"

git commit -m "$COMMIT_MSG" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}  • Commit criado: '$COMMIT_MSG'${NC}"
else
    echo -e "${YELLOW}  • Nenhuma alteração pendente para commit.${NC}"
fi

echo -e "${CYAN}[4/5] Alinhando alterações com a ramificação remota...${NC}"
git pull origin "$BRANCH" --rebase > /dev/null 2>&1

echo -e "${CYAN}[5/5] Enviando dados para o repositório leotdias71/VORTEX-...${NC}"
git push -u origin "$BRANCH" > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}[🟢 VORTEX v4.1] SINCRONIZAÇÃO CONCLUÍDA COM SUCESSO!${NC}"
else
    echo -e "${RED}[🔴 VORTEX v4.1] FALHA NO PUSH: Verifique a conexão de rede ou permissões SSH.${NC}"
fi

echo -e "${CYAN}====================================================${NC}"
