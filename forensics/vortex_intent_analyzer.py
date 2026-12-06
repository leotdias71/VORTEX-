import hashlib, json, os, re, sys, time

BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE, "vortex_db.json")

RULES = {
    "OFENSIVO_DESTRUTIVO": [
        r"\bDROP\s+TABLE\b", r"\bTRUNCATE\s+TABLE\b", r"\brm\s+-rf\b",
        r"/dev/tcp/", r"\bnc\s+-e\b", r"bash\s+-i\b", r"\bmkfs\."
    ],
    "OFUSCADO_SUSPEITO": [
        r"\beval\s*\(", r"\bexec\s*\(", r"b64decode", r"(\\x[0-9a-fA-F]{2}){4,}"
    ],
    "POC_INDICADORES": [
        r"\bcalc(\.exe)?\b", r"\bwhoami\b", r"\buname\b", r"\bSELECT\s+.+\s+FROM\b"
    ]
}

def analyze_file(target_path):
    with open(target_path, "rb") as f:
        raw = f.read()
    sha = hashlib.sha256(raw).hexdigest()
    txt = raw.decode("utf-8", errors="ignore")
    hits = {k: [p for p in pats if re.search(p, txt, re.I)] for k, pats in RULES.items()}

    if hits["OFENSIVO_DESTRUTIVO"]:
        verdict = "OFENSIVO_DESTRUTIVO"
    elif hits["OFUSCADO_SUSPEITO"]:
        verdict = "OFUSCADO_SUSPEITO"
    elif hits["POC_INDICADORES"]:
        verdict = "POC_INOFENSIVO"
    else:
        verdict = "NEUTRO_SEM_MATCH"

    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(DB_PATH, "r+", encoding="utf-8") as f:
        db = json.load(f)
        fs = db.setdefault("forensic_state", {})
        fs.setdefault("intent_analyses", []).append({
            "file": os.path.basename(target_path),
            "sha256": sha,
            "verdict": verdict,
            "hits": {k: v for k, v in hits.items() if v},
            "timestamp": iso
        })
        fs.setdefault("heisenberg_log", []).append({"action": "static_intent_scan", "target": target_path, "timestamp": iso})
        f.seek(0)
        json.dump(db, f, indent=2, ensure_ascii=False)
        f.truncate()
    print(f"VEREDITO: {verdict} | SHA256: {sha[:16]}...")
    return verdict

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 vortex_intent_analyzer.py <arquivo>")
        sys.exit(1)
    analyze_file(sys.argv[1])
