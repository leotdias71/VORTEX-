import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "vortex_db.json"

DEFAULT_STATE = {
    "vortex_version": "4.1",
    "source_reference": "https://www.youtube.com/watch?v=hTvmp5BK2ss",
    "hitl_global_lock": True,
    "agents": {
        "content_strategist": {
            "level": "N2_COLAB_N4_GEMINI",
            "channels": ["instagram", "reels", "x", "linkedin", "newsletter"],
            "hitl_required": True,
            "status": "ready"
        },
        "inbox_agent": {
            "level": "N3_TERMUX",
            "schedule": "08:00",
            "buckets": ["needs_you", "draft_it", "read_later", "ignore"],
            "hitl_required": True,
            "status": "ready"
        },
        "lead_agent": {
            "level": "N3_TERMUX",
            "schedule": "morning_daily",
            "dedup_index": [],
            "hitl_required": True,
            "status": "ready"
        },
        "support_rep": {
            "level": "N3_TERMUX_N4_GEMINI",
            "mode": "24_7_realtime",
            "hitl_required": False,
            "status": "ready"
        }
    },
    "last_sync": None
}


def load_db() -> dict:
    if not DB_PATH.exists():
        return json.loads(json.dumps(DEFAULT_STATE))
    with DB_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if "agents" not in data:
        data["agents"] = DEFAULT_STATE["agents"]
    return data


def save_db(data: dict) -> None:
    data["last_sync"] = datetime.now(timezone.utc).isoformat()
    with DB_PATH.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def triage_inbox_item(subject: str, body: str) -> str:
    text = f"{subject} {body}".lower()
    if any(k in text for k in ("contrato", "urgente", "pagamento", "decisao")):
        return "needs_you"
    if any(k in text for k in ("orcamento", "duvida", "horario", "agendar")):
        return "draft_it"
    if any(k in text for k in ("newsletter", "resumo", "artigo")):
        return "read_later"
    return "ignore"


def register_lead_if_new(domain: str, email: str) -> bool:
    db = load_db()
    lead_hash = hashlib.sha256(f"{domain.strip().lower()}|{email.strip().lower()}".encode("utf-8")).hexdigest()
    dedup_list = db["agents"]["lead_agent"].setdefault("dedup_index", [])
    if lead_hash in dedup_list:
        return False
    dedup_list.append(lead_hash)
    save_db(db)
    return True


if __name__ == "__main__":
    state = load_db()
    save_db(state)
    sample_bucket = triage_inbox_item("Orcamento servico", "Gostaria de agendar um horario.")
    lead_added = register_lead_if_new("exemplo-local.com.br", "contato@exemplo-local.com.br")
    print(json.dumps({
        "db_path": str(DB_PATH),
        "sample_inbox_bucket": sample_bucket,
        "lead_registered_first_time": lead_added,
        "hitl_global_lock": state["hitl_global_lock"]
    }, indent=2, ensure_ascii=False))
