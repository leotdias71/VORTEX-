import json, os, stat
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"

achados_superficie = []
extensoes_sensiveis = {".key", ".pem", ".env", ".bak", ".secret"}

for item in sorted(base.iterdir()):
    if not item.is_file():
        continue
    modo = stat.S_IMODE(item.stat().st_mode)
    modo_octal = oct(modo)
    expõe_grupo_ou_outros = bool(modo & (stat.S_IRGRP | stat.S_IWGRP | stat.S_IROTH | stat.S_IWOTH))
    eh_sensivel = item.suffix.lower() in extensoes_sensiveis or item.name.startswith(".vortex_")

    if eh_sensivel and expõe_grupo_ou_outros:
        achados_superficie.append({
            "arquivo": item.name,
            "permissao_atual": modo_octal,
            "severidade": "ALTA_EXPOSICAO_PERMISSAO",
            "recomendacao": "Restringir para 0600 (chmod 0o600)"
        })

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["surface_audit_avs_agc"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["AVS", "AGC"],
    "total_achados": len(achados_superficie),
    "achados": achados_superficie,
    "status": "SURFACE_AUDIT_AVS_AGC_OK"
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("SURFACE_AUDIT_AVS_AGC_OK | achados:", len(achados_superficie))
