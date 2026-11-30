#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import time
import fcntl
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
BLACKLIST_PATH = BASE_DIR / "vortex_blacklist.json"
EXPORT_PATH = BASE_DIR / "vortex_colab_export.json"
LOCK_PATH = BASE_DIR / ".vortex_state.lock"


def _read_json_safe(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def build_colab_export() -> dict:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    now_ts = time.time()
    now_iso = datetime.now(timezone.utc).isoformat()

    with open(LOCK_PATH, "w", encoding="utf-8") as lock_f:
        fcntl.flock(lock_f.fileno(), fcntl.LOCK_EX)
        try:
            db_data = _read_json_safe(DB_PATH, {"vortex_version": "4.1", "security_incidents": []})
            bl_data = _read_json_safe(BLACKLIST_PATH, {"blocked_ips": {}})
        finally:
            fcntl.flock(lock_f.fileno(), fcntl.LOCK_UN)

    blocked_ips = bl_data.get("blocked_ips", {})
    active_bans = {
        ip: meta for ip, meta in blocked_ips.items()
        if meta.get("expires_epoch", 0) > now_ts
    }
    incidents = db_data.get("security_incidents", [])

    scores = [inc.get("risk_score", 0) for inc in incidents if isinstance(inc.get("risk_score"), (int, float))]
    avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0

    export_payload = {
        "schema_version": "VORTEX-AEO-1.0",
        "exported_at_utc": now_iso,
        "source_agent": "TERMUX_NIVEL_3_AOSTJ_APDVE",
        "target_agent": "GOOGLE_COLAB_NIVEL_2_AEO",
        "metrics": {
            "total_recorded_incidents": len(incidents),
            "active_blocked_ips_count": len(active_bans),
            "total_blacklist_entries": len(blocked_ips),
            "average_incident_risk_score": avg_score
        },
        "active_blocked_ips": active_bans,
        "recent_incidents": incidents[-50:],
        "last_aostj_audit": db_data.get("last_aostj_audit", {})
    }

    EXPORT_PATH.write_text(json.dumps(export_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return export_payload


if __name__ == "__main__":
    result = build_colab_export()
    print(f"EXPORT_OK={EXPORT_PATH} | INCIDENTS={result['metrics']['total_recorded_incidents']} | ACTIVE_BANS={result['metrics']['active_blocked_ips_count']}")
