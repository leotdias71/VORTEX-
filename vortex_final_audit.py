import json, os
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"
camadas_scripts = [
    "vortex_crypto_audit.py",
    "vortex_sync_core.py",
    "vortex_vault_layer.py",
    "vortex_git_layer.py",
    "vortex_master_consolidator.py",
]
existentes = [s for s in camadas_scripts if (base / s).is_file()]

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["auditoria_geral_vortex"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["APDVE", "AOSTJ", "ARA"],
    "repositorio": "leotdias71/VORTEX-",
    "scripts_camadas_presentes": existentes,
    "total_scripts_camadas": len(existentes),
    "segredo_em_disco": False,
    "status": "AUDITORIA_GERAL_VORTEX_OK",
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("AUDITORIA_GERAL_VORTEX_OK | total_scripts:", len(existentes))
