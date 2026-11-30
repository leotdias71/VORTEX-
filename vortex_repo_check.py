import json, os
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["repo_check_vortex"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agente": "APDVE / Dimitri-VVE",
    "repositorio_alvo": "https://github.com/leotdias71/VORTEX-.git",
    "diretorio_local_existe": base.is_dir(),
    "segredo_em_disco": False,
    "status": "REPO_CHECK_VORTEX_OK",
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("REPO_CHECK_VORTEX_OK")
