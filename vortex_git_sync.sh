#!/data/data/com.termux/files/usr/bin/bash
cd $PREFIX/opt/sistema_comercial
if [ -d ".git" ]; then
    git add vortex_db.json
    git commit -m "Vortex Auto-Sync: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
    git push origin main
    echo "[OK] Sincronização concluída com o repositório leotdias71/VORTEX-"
else
    echo "[ERRO] Repositório Git não inicializado em $PREFIX/opt/sistema_comercial"
fi
