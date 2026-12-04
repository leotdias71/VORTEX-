#!/data/data/com.termux/files/usr/bin/bash
BASE="$PREFIX/opt/sistema_comercial"
cd "$BASE" || exit 1

if ! command -v git >/dev/null 2>&1; then
  echo "[ERRO] git nao instalado. Rode: pkg install git"
  exit 1
fi

echo "[1/3] Auditando integridade dos modulos Python..."
python3 "$BASE/vortex_orchestrator.py" --audit | grep -q '"ERROR' && {
  echo "[BLOQUEADO] Erro de sintaxe detectado. Commit abortado."
  exit 1
}

if [ ! -d "$BASE/.git" ]; then
  git init
  git branch -M main
  echo "[INFO] Repositorio Git inicializado. Configure o remote com:"
  echo "git remote add origin https://github.com/leotdias71/VORTEX-.git"
fi

echo "[2/3] Preparando commit seguro..."
git add .gitignore *.py *.sh vortex_db.json 2>/dev/null
git commit -m "vortex-sync: $(date -u +%Y-%m-%dT%H:%M:%SZ)" || echo "[INFO] Nada novo para commitar."

echo "[3/3] Verificando remote..."
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin main
else
  echo "[PENDENTE] Remote 'origin' nao configurado ainda."
fi
