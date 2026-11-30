#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import time
import fcntl
import hashlib
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
BLACKLIST_PATH = BASE_DIR / "vortex_blacklist.json"
CG_PATH = BASE_DIR / "vortex_context_graph.json"
LOCK_PATH = BASE_DIR / ".vortex_state.lock"


def _load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def build_and_sync_context_graph() -> dict:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).isoformat()

    with open(LOCK_PATH, "w", encoding="utf-8") as lock_f:
        fcntl.flock(lock_f.fileno(), fcntl.LOCK_EX)
        try:
            db_data = _load_json(DB_PATH, {"vortex_version": "4.1", "security_incidents": []})
            bl_data = _load_json(BLACKLIST_PATH, {"blocked_ips": {}})
            cg_data = _load_json(CG_PATH, {
                "schema": "VORTEX-KG-CG-4.1",
                "knowledge_graph": {"entities": {}, "relations": []},
                "context_graph": {"causal_chain": []}
            })

            # 1. Atualiza Knowledge Graph (Entidades e Relações Estáticas)
            entities = cg_data["knowledge_graph"]["entities"]
            entities["node_gemini_n4"] = {"type": "AGENT", "level": 4, "role": "ROOT_ORCHESTRATOR"}
            entities["node_termux_n3"] = {"type": "AGENT", "level": 3, "role": "AC_APDVE_AOSTJ"}
            entities["node_colab_n2"] = {"type": "AGENT", "level": 2, "role": "AEO_ANALYTICS"}
            entities["local_runtime"] = {"type": "ENVIRONMENT", "path": str(BASE_DIR)}

            cg_data["knowledge_graph"]["relations"] = [
                {"from": "node_gemini_n4", "rel": "ORCHESTRATES", "to": "node_termux_n3"},
                {"from": "node_termux_n3", "rel": "PERSISTS_IN", "to": "local_runtime"},
                {"from": "node_termux_n3", "rel": "EXPORTS_TO", "to": "node_colab_n2"}
            ]

            # 2. Atualiza Context Graph (Cadeia Causal Temporal de Eventos e Ações)
            chain = cg_data["context_graph"]["causal_chain"]
            existing_ids = {item["event_id"] for item in chain}
            prev_id = chain[-1]["event_id"] if chain else "GENESIS_VORTEX_4_1"

            for inc in db_data.get("security_incidents", []):
                raw_key = f"{inc.get('timestamp_utc')}|{inc.get('source_ip')}|{inc.get('reason')}"
                event_id = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:16]
                if event_id in existing_ids:
                    continue

                ip = inc.get("source_ip", "unknown")
                entities[f"actor_{ip}"] = {"type": "EXTERNAL_SOURCE", "ip": ip}

                node = {
                    "event_id": event_id,
                    "parent_event_id": prev_id,
                    "timestamp_utc": inc.get("timestamp_utc", now_iso),
                    "trigger": inc.get("reason", "UNKNOWN_SIGNAL"),
                    "target_entity": "local_runtime",
                    "actor_entity": f"actor_{ip}",
                    "executor_agent": "node_termux_n3",
                    "action_taken": inc.get("action", "LOGGED"),
                    "risk_score": inc.get("risk_score", 0),
                    "outcome_state": "ACTIVE_BAN" if ip in bl_data.get("blocked_ips", {}) else "MONITORED"
                }
                chain.append(node)
                existing_ids.add(event_id)
                prev_id = event_id

            cg_data["context_graph"]["causal_chain"] = chain[-200:]
            cg_data["last_updated_utc"] = now_iso

            CG_PATH.write_text(json.dumps(cg_data, indent=2, ensure_ascii=False), encoding="utf-8")
            db_data["context_graph_summary"] = {
                "last_sync_utc": now_iso,
                "total_entities": len(entities),
                "causal_chain_length": len(cg_data["context_graph"]["causal_chain"]),
                "head_event_id": prev_id
            }
            DB_PATH.write_text(json.dumps(db_data, indent=2, ensure_ascii=False), encoding="utf-8")
            return db_data["context_graph_summary"]
        finally:
            fcntl.flock(lock_f.fileno(), fcntl.LOCK_UN)


if __name__ == "__main__":
    summary = build_and_sync_context_graph()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
