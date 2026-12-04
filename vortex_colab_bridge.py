#!/usr/bin/env python3
import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
DB_PATH, BRIDGE_OUT = BASE_DIR / "vortex_db.json", BASE_DIR / "colab_bridge_packet.json"

def export_colab_packet() -> dict:
    db = json.loads(DB_PATH.read_text(encoding="utf-8")) if DB_PATH.exists() else {}
    wbe = db.get("wbe_module", {})
    pkt = {"bridge_version": "v4.1-colab-bridge", "exported_at": datetime.now(timezone.utc).isoformat(), "source_env": "Termux-N3", "target_env": "Colab-N2", "target_agents": ["ACV", "AECL", "AEO"], "active_clone_sha256": wbe.get("clone_sha256"), "last_fidelity": wbe.get("last_fidelity", 0.0), "sync_status": "READY_FOR_COLAB" if wbe else "INIT_REQUIRED"}
    pkt["packet_checksum"] = hashlib.sha256(json.dumps(pkt, sort_keys=True).encode()).hexdigest()[:16]
    BRIDGE_OUT.write_text(json.dumps(pkt, indent=2, ensure_ascii=False), encoding="utf-8")
    return pkt

if __name__ == "__main__":
    print(json.dumps(export_colab_packet(), indent=2, ensure_ascii=False))
