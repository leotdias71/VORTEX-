import json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "vortex_db.json"


def generate_weekly_fanout(transcript_text: str, topic: str) -> dict:
    clean = " ".join(transcript_text.split())
    hook = clean[:140] + ("..." if len(clean) > 140 else "")
    return {
        "topic": topic,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending_hitl_approval",
        "channels": {
            "reels": f"[GANCHO 3s] {hook}\n[DESENVOLVIMENTO] {clean[:400]}\n[CTA] Comente para receber o guia.",
            "instagram_carousel": [f"Slide 1: {topic}", f"Slide 2: {hook}", "Slide 3: Aplicacao pratica."],
            "x_thread": [f"1/ {topic}: {hook}", f"2/ Resumo tecnico: {clean[:220]}"],
            "linkedin": f"{topic}\n\n{clean[:700]}\n\nQual ponto voce aplicaria hoje?",
            "newsletter": f"Assunto: {topic}\n\n{clean}"
        }
    }


if __name__ == "__main__":
    txt = "Quatro agentes de IA podem operar conteudo, caixa de entrada, prospecao e suporte com aprovacao humana."
    out = generate_weekly_fanout(txt, "Arquitetura Multiagente Vortex")
    db = json.loads(DB_PATH.read_text(encoding="utf-8")) if DB_PATH.exists() else {}
    cs = db.setdefault("agents", {}).setdefault("content_strategist", {})
    cs["last_fanout"] = out
    db["last_sync"] = datetime.now(timezone.utc).isoformat()
    DB_PATH.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"content_fanout_saved": True, "channels": list(out["channels"].keys()), "status": out["status"]}, indent=2, ensure_ascii=False))
