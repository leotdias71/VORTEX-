#!/data/data/com.termux/files/usr/bin/bash
BASE="$PREFIX/opt/sistema_comercial"
FDIR="$BASE/forensics"
ERR=0

echo "[1/4] Auditando modulos Python..."
for pyf in "$FDIR"/*.py; do
    [ -f "$pyf" ] || continue
    if python3 -m py_compile "$pyf"; then
        echo "  OK: $(basename "$pyf")"
    else
        echo "  ERRO_PY: $pyf"; ERR=$((ERR+1))
    fi
done

echo "[2/4] Auditando scripts Bash..."
for shf in "$FDIR"/*.sh; do
    [ -f "$shf" ] || continue
    if bash -n "$shf"; then
        echo "  OK: $(basename "$shf")"
    else
        echo "  ERRO_SH: $shf"; ERR=$((ERR+1))
    fi
done

echo "[3/4] Auditando vortex_db.json..."
if python3 -c "import json; json.load(open('$BASE/vortex_db.json', encoding='utf-8'))"; then
    echo "  OK: vortex_db.json integro"
else
    echo "  ERRO_JSON: vortex_db.json"; ERR=$((ERR+1))
fi

if [ "$ERR" -ne 0 ]; then
    echo "ABORTADO: $ERR falha(s) na auditoria."
    return 1 2>/dev/null || exit 1
fi

echo "[4/4] Sincronizando com leotdias71/VORTEX-..."
cd "$BASE" || return 1 2>/dev/null || exit 1
if [ -d ".git" ]; then
    git add forensics/*.py forensics/*.sh vortex_db.json
    git commit -m "chore(forensics): sync modulos forenses Vortex v4.1" || echo "Nada novo para commit."
    git push origin HEAD || echo "Aviso: verifique autenticacao/rede do git push."
else
    echo "Aviso: $BASE nao eh um repositorio git inicializado."
fi
