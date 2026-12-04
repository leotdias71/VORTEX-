import argparse
import json
import py_compile
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "vortex_db.json"
MODULES = [
    "vortex_agents_clone.py",
    "vortex_voice_auditor.py",
    "vortex_support_daemon.py",
    "vortex_content_colab.py",
    "vortex_orchestrator.py",
]


def load_db() -> dict:
    return json.loads(DB_PATH.read_text(encoding="utf-8")) if DB_PATH.exists() else {}


def save_db(db: dict) -> None:
    db["last_sync"] = datetime.now(timezone.utc).isoformat()
    DB_PATH.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")


def run_audit() -> dict:
    results = {}
    for mod in MODULES:
        p = BASE_DIR / mod
        if not p.exists():
            results[mod] = "MISSING"
            continue
        try:
            py_compile.compile(str(p), doraise=True)
            results[mod] = "OK"
        except Exception as exc:
            results[mod] = f"ERROR: {exc}"
    db = load_db()
    db.setdefault("orchestrator", {})["last_audit"] = results
    save_db(db)
    return results


def get_hitl_queue() -> dict:
    db = load_db()
    agents = db.get("agents", {})
    leads = [a for a in agents.get("lead_agent", {}).get("audits", []) if a.get("status") == "pending_hitl_approval"]
    fanout = agents.get("content_strategist", {}).get("last_fanout", {})
    content_pending = fanout.get("status") == "pending_hitl_approval"
    escalated = [l for l in agents.get("support_rep", {}).get("logs", []) if l.get("escalated")]
    return {"lead_drafts_pending": len(leads), "content_fanout_pending": content_pending, "support_escalated": len(escalated)}


def approve_content() -> str:
    db = load_db()
    cs = db.get("agents", {}).get("content_strategist", {}).get("last_fanout")
    if not cs:
        return "Nenhum fanout encontrado."
    cs["status"] = "approved_by_hitl"
    save_db(db)
    return "Content Strategist aprovado via HITL."


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--queue", action="store_true")
    ap.add_argument("--approve-content", action="store_true")
    args = ap.parse_args()
    out = {}
    if args.audit or not any(vars(args).values()):
        out["audit"] = run_audit()
    if args.queue or not any(vars(args).values()):
        out["hitl_queue"] = get_hitl_queue()
    if args.approve_content:
        out["action"] = approve_content()
    print(json.dumps(out, indent=2, ensure_ascii=False))
