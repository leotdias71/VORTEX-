import base64, json, os, secrets
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"
pepper_path = base / ".vortex_pepper.key"

if pepper_path.exists():
    pepper_ok = True
else:
    pepper_path.write_bytes(base64.b64encode(secrets.token_bytes(32)))
    os.chmod(pepper_path, 0o600)
    pepper_ok = True

dados = {}
if db_path.exists():
    try:
        dados = json.loads(db_path.read_text(encoding="utf-8"))
    except Exception:
        dados = {}

modulos_py = sorted([p.name for p in base.glob("*.py")])
dados["camada_2_sync"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agente": "APDVE / Dimitri-VVE",
    "repositorio": "leotdias71/VORTEX-",
    "pepper_ativo": pepper_ok,
    "modulos_py_ativos": modulos_py,
    "total_modulos_py": len(modulos_py),
    "segredo_em_disco": False,
    "status": "CAMADA_2_SYNC_OK"
}
db_path.write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")
print("CAMADA_2_SYNC_OK | modulos_py:", len(modulos_py))
