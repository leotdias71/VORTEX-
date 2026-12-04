import hashlib
import json
import re
import socket
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "vortex_db.json"

DEFAULT_VOICE_PROFILE = {
    "max_avg_sentence_words": 22,
    "preferred_tone": "direto_tecnico_consultivo",
    "forbidden_phrases": [
        "espero que este e-mail o encontre bem",
        "sinergia",
        "alavancar resultados",
        "solucao holistica",
        "prezado cliente"
    ]
}


class LightweightHTMLAuditor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.has_viewport = False
        self.has_title = False
        self.in_title = False
        self.title_text = ""
        self.has_description = False
        self.h1_count = 0
        self.has_form = False
        self.has_contact_link = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "meta":
            name = attr_map.get("name", "").lower()
            if name == "viewport":
                self.has_viewport = True
            elif name == "description" and attr_map.get("content", "").strip():
                self.has_description = True
        elif tag == "title":
            self.has_title = True
            self.in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "form":
            self.has_form = True
        elif tag == "a":
            href = attr_map.get("href", "").lower()
            if any(p in href for p in ("tel:", "mailto:", "wa.me", "api.whatsapp.com")):
                self.has_contact_link = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data.strip()


def load_db() -> dict:
    if not DB_PATH.exists():
        return {"vortex_version": "4.1", "voice_profile": DEFAULT_VOICE_PROFILE, "agents": {}}
    with DB_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("voice_profile", DEFAULT_VOICE_PROFILE)
    data.setdefault("agents", {}).setdefault("lead_agent", {})
    data["agents"]["lead_agent"].setdefault("dedup_index", [])
    data["agents"]["lead_agent"].setdefault("audits", [])
    return data


def save_db(data: dict) -> None:
    data["last_sync"] = datetime.now(timezone.utc).isoformat()
    with DB_PATH.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def analyze_voice_compliance(text: str, profile: dict | None = None) -> dict:
    prof = profile or DEFAULT_VOICE_PROFILE
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    avg = round(sum(len(s.split()) for s in sents) / (len(sents) or 1), 2)
    hits = [p for p in prof["forbidden_phrases"] if p in text.lower()]
    return {"sentences": len(sents), "avg_words": avg, "forbidden_hits": hits, "voice_approved": not hits and avg <= prof["max_avg_sentence_words"]}


def audit_website(url: str, timeout: float = 8.0) -> dict:
    norm = url if url.startswith(("http://", "https://")) else f"https://{url}"
    host = re.sub(r"^https?://", "", norm).split("/")[0].split(":")[0]
    findings, code, ttfb, parser = [], None, None, LightweightHTMLAuditor()
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=5.0) as sk, ctx.wrap_socket(sk, server_hostname=host) as ss:
            exp = datetime.strptime(ss.getpeercert()["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
            if (exp - datetime.now(timezone.utc)).days < 15:
                findings.append("Certificado SSL proximo do vencimento.")
    except Exception:
        findings.append("Falha HTTPS/TLS na porta 443.")
    req = urllib.request.Request(norm, headers={"User-Agent": "VortexAuditor/4.1"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code, ttfb = r.getcode(), round((time.monotonic() - t0) * 1000, 1)
            parser.feed(r.read(200_000).decode("utf-8", errors="ignore"))
    except Exception as e:
        findings.append(f"Erro acesso web: {type(e).__name__}.")
    if code == 200 and not parser.has_viewport:
        findings.append("Ausencia de meta viewport mobile.")
    return {"url": norm, "hostname": host, "status_code": code, "ttfb_ms": ttfb, "findings": findings}


if __name__ == "__main__":
    db = load_db()
    sample = {"url": "https://exemplo-local.com.br", "hostname": "exemplo-local.com.br", "status_code": 200, "ttfb_ms": 3100.0, "findings": ["Ausencia de meta viewport mobile."]}
    body = "Ola, equipe. Identifiquei ausencia de meta viewport mobile em exemplo-local.com.br."
    vc = analyze_voice_compliance(body)
    lh = hashlib.sha256(b"exemplo-local.com.br|contato@exemplo-local.com.br").hexdigest()
    if lh not in db["agents"]["lead_agent"]["dedup_index"]:
        db["agents"]["lead_agent"]["dedup_index"].append(lh)
    db["agents"]["lead_agent"]["audits"].append({"audit": sample, "draft": body, "voice_check": vc, "status": "pending_hitl_approval"})
    save_db(db)
    print(json.dumps({"voice_approved": vc["voice_approved"], "findings": len(sample["findings"]), "db_synced": str(DB_PATH)}, indent=2, ensure_ascii=False))
