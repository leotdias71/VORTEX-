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
CG_PATH = BASE_DIR / "vortex_context_graph.json"
LOCK_PATH = BASE_DIR / ".vortex_state.lock"


def _audit_and_fix_json(path: Path, default_obj: dict) -> tuple:
    status = "OK"
    if not path.exists():
        path.write_text(json.dumps(default_obj, indent=2, ensure_ascii=False), encoding="utf-8")
        return default_obj, "CREATED"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            path.write_text(json.dumps(default_obj, indent=2, ensure_ascii=False), encoding="utf-8")
            return default_obj, "REPAIRED_NON_DICT"
        return raw, status
    except json.JSONDecodeError:
        corrupted_backup = path.with_suffix(f".corrupt.{int(time.time())}.bak")
        path.replace(corrupted_backup)
        path.write_text(json.dumps(default_obj, indent=2, ensure_ascii=False), encoding="utf-8")
        return default_obj, f"REPAIRED_FROM_CORRUPT({corrupted_backup.name})"


def run_maintenance() -> dict:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    now_ts = time.time()
    now_iso = datetime.now(timezone.utc).isoformat()

    with open(LOCK_PATH, "w", encoding="utf-8") as lock_f:
        fcntl.flock(lock_f.fileno(), fcntl.LOCK_EX)
        try:
            db_data, db_status = _audit_and_fix_json(
                DB_PATH, {"vortex_version": "4.1", "security_incidents": []}
            )
            bl_data, bl_status = _audit_and_fix_json(
                BLACKLIST_PATH, {"blocked_ips": {}}
            )
            cg_data, cg_status = _audit_and_fix_json(
                CG_PATH, {
                    "schema": "VORTEX-KG-CG-4.1",
                    "knowledge_graph": {"entities": {}, "relations": []},
                    "context_graph": {"causal_chain": []}
                }
            )

            blocked_ips = bl_data.get("blocked_ips", {})
            if not isinstance(blocked_ips, dict):
                blocked_ips = {}

            expired_ips = [
                ip for ip, meta in blocked_ips.items()
                if isinstance(meta, dict) and float(meta.get("expires_epoch", 0)) <= now_ts
            ]
            for ip in expired_ips:
                del blocked_ips[ip]

            bl_data["blocked_ips"] = blocked_ips
            BLACKLIST_PATH.write_text(json.dumps(bl_data, indent=2, ensure_ascii=False), encoding="utf-8")

            chain = cg_data.get("context_graph", {}).get("causal_chain", [])
            chain_len = len(chain) if isinstance(chain, list) else 0
            incidents = db_data.get("security_incidents", [])
            inc_len = len(incidents) if isinstance(incidents, list) else 0

            maintenance_report = {
                "checked_at_utc": now_iso,
                "files_status": {
                    "vortex_db.json": db_status,
                    "vortex_blacklist.json": bl_status,
                    "vortex_context_graph.json": cg_status
                },
                "expired_bans_removed": len(expired_ips),
                "active_bans_remaining": len(blocked_ips),
                "incidents_count": inc_len,
                "causal_chain_events": chain_len
            }

            db_data["last_maintenance"] = maintenance_report
            DB_PATH.write_text(json.dumps(db_data, indent=2, ensure_ascii=False), encoding="utf-8")
            return maintenance_report
        finally:
            fcntl.flock(lock_f.fileno(), fcntl.LOCK_UN)


if __name__ == "__main__":
    print(json.dumps(run_maintenance(), indent=2, ensure_ascii=False))
