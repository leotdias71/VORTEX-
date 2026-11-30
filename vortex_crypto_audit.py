import hashlib, itertools, json, os, re, time
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"

def classificar_hash(h: str) -> str:
    h = h.strip()
    if re.fullmatch(r"[a-fA-F0-9]{32}", h):
        return "MD5 (Critico - GPU rapida)"
    if re.fullmatch(r"[a-fA-F0-9]{40}", h):
        return "SHA-1 (Critico - GPU rapida)"
    if re.fullmatch(r"[a-fA-F0-9]{64}", h):
        return "SHA-256 (Rapido - usar Argon2id/bcrypt em senhas)"
    if h.startswith("$argon2"):
        return "Argon2 (Resiliente - memory-hard)"
    if h.startswith(("$2a$", "$2b$", "$2y$")):
        return "bcrypt (Resiliente - custo adaptativo)"
    return "DESCONHECIDO"

def emular_mutacoes(palavras: list[str]) -> list[str]:
    mapa = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$"})
    sufixos = ["", "123", "2026", "!"]
    saida = set()
    for p in palavras:
        for base_p in {p.lower(), p.capitalize(), p.lower().translate(mapa)}:
            for s in sufixos:
                saida.add(f"{base_p}{s}")
    return sorted(saida)

t0 = time.perf_counter()
alvo_hash = hashlib.sha256(b"Vortex2026!").hexdigest()
candidatos = emular_mutacoes(["vortex", "admin"])
achou = any(hashlib.sha256(c.encode()).hexdigest() == alvo_hash for c in candidatos)
dt = round(time.perf_counter() - t0, 6)

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["crypto_audit_base"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "agente": "ARA + AOSTJ",
    "tipo_hash_exemplo": classificar_hash(alvo_hash),
    "candidatos_emulados": len(candidatos),
    "encontrado_no_dicionario_base": achou,
    "tempo_cpu_seg": dt,
    "padrao_pqc_alvo": ["FIPS 203 (ML-KEM)", "FIPS 204 (ML-DSA)", "FIPS 205 (SLH-DSA)", "Argon2id"]
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("CAMADA_1_AUDIT_OK | candidatos:", len(candidatos), "| tempo_seg:", dt)
