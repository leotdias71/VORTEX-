#!/usr/bin/env python3
import json, os
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
DB_PATH, WEIGHTS_IN = BASE_DIR / "vortex_db.json", BASE_DIR / "colab_trained_weights.json"

def sync_colab_weights() -> dict:
    if not WEIGHTS_IN.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {WEIGHTS_IN}")
    trained = json.loads(WEIGHTS_IN.read_text(encoding="utf-8"))
    db = json.loads(DB_PATH.read_text(encoding="utf-8")) if DB_PATH.exists() else {}
    wbe = db.setdefault("wbe_module", {})
    wbe["colab_sync"] = {
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "source_clone_sha256": trained.get("source_clone_sha256"),
        "calibrated_fidelity": trained.get("calibrated_fidelity"),
        "trained_weights": trained.get("trained_weights", {}),
        "status": trained.get("status", "UNKNOWN"),
    }
    if trained.get("calibrated_fidelity"):
        wbe["last_fidelity"] = trained["calibrated_fidelity"]
    tmp = DB_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(DB_PATH)
    return wbe["colab_sync"]

if __name__ == "__main__":
    print(json.dumps(sync_colab_weights(), indent=2, ensure_ascii=False))
