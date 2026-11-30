import getpass, hashlib, hmac, json, os, secrets
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"
pepper_path = base / ".vortex_pepper.key"

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
alvos = ["app.py", "app_crypto.py", "aostj_audit.py", "aostj_ara_loop_audit.py", "vortex_sync_core.py", "vortex_state.json"]
hashes_modulos = {}

for nome in alvos:
    arq = base / nome
    if arq.exists() and arq.is_file():
        hashes_modulos[nome] = hashlib.sha256(arq.read_bytes()).hexdigest()

db["integrity_manifest"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "agente": "APDVE / Dimitri-VVE",
    "modulos_verificados": hashes_modulos,
    "db_json_valido": True
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("INTEGRIDADE_OK | modulos:", len(hashes_modulos))

resp = input("Deseja cadastrar token em memoria agora? [s/N]: ").strip().lower()
if resp == "s":
    if pepper_path.exists():
        pepper = bytes.fromhex(pepper_path.read_text(encoding="utf-8").strip())
    else:
        pepper = secrets.token_bytes(32)
        pepper_path.write_text(pepper.hex(), encoding="utf-8")
        os.chmod(pepper_path, 0o600)
    rotulo = input("Rotulo (ex.: GITHUB_PAT_VORTEX): ").strip() or "GITHUB_PAT_VORTEX"
    tok = getpass.getpass("Token (oculto, so em RAM): ")
    if tok:
        os.environ[rotulo] = tok
        fp = hashlib.sha256(tok.encode()).hexdigest()[:12]
        mac_prefix = hmac.new(pepper, tok.encode(), hashlib.sha512).hexdigest()[:20]
        db["memory_token_state"] = {
            "rotulo": rotulo,
            "fingerprint": fp,
            "hmac_prefix": mac_prefix,
            "em_memoria": True,
            "em_disco": False,
            "utc": datetime.now(timezone.utc).isoformat()
        }
        db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
        print("MEMORIA_TOKEN_OK | fingerprint:", fp)
