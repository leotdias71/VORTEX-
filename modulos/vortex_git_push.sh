#!/data/data/com.termux/files/usr/bin/bash
REPO_DIR="${1:-$PREFIX/opt/sistema_comercial}"
COMMIT_MSG="${2:-chore(vortex): atualiza modulos e consolidado iara}"

if [ ! -d "$REPO_DIR/.git" ]; then
  echo "[ERRO AOSTJ/GIT] Diretorio nao e um repositorio Git valido: $REPO_DIR"
  exit 1
fi

cd "$REPO_DIR" || exit 1
git add modulos/*.sh modulos/*.py

BLOQUEADOS=$(git diff --cached --name-only | grep -E '(\.env$|secret|credential|token|password|id_rsa|\.pem$|\.key$|vortex_db\.json$)')
if [ -n "$BLOQUEADOS" ]; then
  echo "[BLOQUEADO AOSTJ] Arquivo sensivel detectado no stage. Revertendo stage:"
  echo "$BLOQUEADOS"
  git reset HEAD -- $BLOQUEADOS >/dev/null 2>&1
  exit 1
fi

if git diff --cached --quiet; then
  echo "[VORTEX GIT] Nenhuma alteracao nova em modulos para commit."
  exit 0
fi

git commit -m "$COMMIT_MSG" && git push origin HEAD
