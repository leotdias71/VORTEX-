import json, os
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["manifesto_integracao_vortex"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["APDVE", "AOSTJ", "ARA"],
    "repositorio": "leotdias71/VORTEX-",
    "camadas_consolidadas": ["Camada 1", "Camada 2", "Camada 3", "Camada 4", "Camada 5"],
    "segredo_em_disco": False,
    "status": "MANIFEST_INTEGRACAO_OK",
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("MANIFEST_INTEGRACAO_OK")
