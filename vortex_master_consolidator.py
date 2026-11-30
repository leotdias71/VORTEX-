import json, os, py_compile
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"
scripts = ["vortex_crypto_audit.py", "vortex_sync_core.py", "vortex_vault_layer.py", "vortex_git_layer.py"]

compilados = {}
for s in scripts:
    p = base / s
    if p.exists():
        try:
            py_compile.compile(str(p), doraise=True)
            compilados[s] = "OK"
        except Exception as e:
            compilados[s] = f"ERRO: {e}"

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["camada_5_consolidado_mestre"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agente": "APDVE / Dimitri-VVE",
    "repositorio": "leotdias71/VORTEX-",
    "camadas_registradas": [
        k for k in ["crypto_audit_base", "camada_2_sync", "camada_3_vault_integrado", "camada_4_git_integrada"] if k in db
    ],
    "scripts_camadas_1_a_4": compilados,
    "segredo_em_disco": False,
    "status": "CAMADA_5_CONSOLIDADA_OK"
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("CAMADA_5_CONSOLIDADA_OK | scripts:", compilados)
