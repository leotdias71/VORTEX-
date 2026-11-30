#!/usr/bin/env python3
import os, sys, json, time, urllib.request
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
sys.path.insert(0, str(BASE_DIR))

from vortex_engine_mesh import MasterStateCheckpointer, MemoryTelemetry

SECURITY_HEADERS = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
    "Permissions-Policy"
]

def audit_url(url, timeout=8):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "VortexAudit-AOSTJ/4.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            present = [h for h in SECURITY_HEADERS if h.lower() in headers]
            missing = [h for h in SECURITY_HEADERS if h.lower() not in headers]
            score = round((len(present) / len(SECURITY_HEADERS)) * 100.0, 1)
            return {
                "url": url,
                "status_code": resp.status,
                "https_ativo": url.startswith("https://"),
                "score_conformidade_pct": score,
                "cabecalhos_presentes": present,
                "cabecalhos_ausentes": missing
            }
    except Exception as exc:
        return {"url": url, "erro": str(exc), "score_conformidade_pct": 0.0}

def run_audit_batch(targets):
    ckpt = MasterStateCheckpointer()
    mb = MemoryTelemetry.microbatch_size(len(targets), cost=3.0)
    findings = []
    for i in range(0, len(targets), mb):
        for target in targets[i:i + mb]:
            findings.append(audit_url(target))
    avg_score = round(sum(f.get("score_conformidade_pct", 0.0) for f in findings) / max(1, len(findings)), 2)
    h = ckpt.save({"ultima_auditoria_media_pct": avg_score, "alvos_auditados": len(findings)})
    laudo_path = BASE_DIR / f"laudo_conformidade_{h}.json"
    laudo = {
        "sistema": "Vortex v4.1 - AOSTJ Compliance Audit",
        "data_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "checkpoint_hash": h,
        "media_conformidade_pct": avg_score,
        "resultados": findings
    }
    laudo_path.write_text(json.dumps(laudo, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"laudo_gerado": str(laudo_path), "checkpoint_hash": h, "resumo": findings}

if __name__ == "__main__":
    alvos = sys.argv[1:] if len(sys.argv) > 1 else ["https://example.com"]
    print(json.dumps(run_audit_batch(alvos), indent=2, ensure_ascii=False))
