#!/data/data/com.termux/files/usr/bin/bash
cd $PREFIX/opt/sistema_comercial
if [ -d ".git" ]; then
    git add vortex_db.json *.py *.sh 2>/dev/null
    git commit -m "APDVE Final Audit & Retroactive Sync: 23 Architectures - $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
    git push origin main
    echo "[OK] Auditoria retroativa e sincronização final enviadas com sucesso para leotdias71/VORTEX-"
else
    echo "[INFO] Inicializando repositório Git local..."
    git init
    git remote add origin https://github.com/leotdias71/VORTEX-.git
    git add vortex_db.json *.py *.sh 2>/dev/null
    git commit -m "APDVE Initial Commit: Eco Vortex v4.1 - $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
    git branch -M main
    git push -u origin main
fi
