import json
import re
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "vortex_db.json"

DEFAULT_KB = [
    {"id": "horario", "q": "horario funcionamento atendimento segunda sexta", "a": "Nosso atendimento funciona de segunda a sexta, das 08h as 18h. Voce pode deixar sua duvida aqui a qualquer hora."},
    {"id": "orcamento", "q": "preco valor orcamento servico plano", "a": "Os valores variam conforme o escopo tecnico. Envie seu dominio ou necessidade para prepararmos uma proposta objetiva."},
    {"id": "prazo", "q": "prazo entrega tempo implementacao", "a": "A implementacao inicial dos modulos leva de 3 a 7 dias uteis apos a aprovacao do escopo."}
]


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def answer_customer(query: str) -> dict:
    db = json.loads(DB_PATH.read_text(encoding="utf-8")) if DB_PATH.exists() else {}
    kb = db.get("support_kb", DEFAULT_KB)
    db["support_kb"] = kb
    q_tokens = tokenize(query)
    best, best_score = None, 0.0
    for item in kb:
        ref = tokenize(item["q"])
        score = len(q_tokens & ref) / (len(q_tokens | ref) or 1)
        if score > best_score:
            best, best_score = item, score
    escalated = best_score < 0.15 or best is None
    reply = "Recebi sua mensagem. Encaminhei para analise direta da equipe e retornaremos logo." if escalated else best["a"]
    log = {"query": query, "reply": reply, "score": round(best_score, 3), "escalated": escalated, "at": datetime.now(timezone.utc).isoformat()}
    sup = db.setdefault("agents", {}).setdefault("support_rep", {})
    sup.setdefault("logs", []).append(log)
    db["last_sync"] = datetime.now(timezone.utc).isoformat()
    DB_PATH.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    return log


if __name__ == "__main__":
    print(json.dumps(answer_customer("Qual o prazo de implementacao e horario?"), indent=2, ensure_ascii=False))
