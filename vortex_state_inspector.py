import json, os
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"

if not db_path.exists():
    print("VORTEX_DB_NAO_ENCONTRADO")
else:
    db = json.loads(db_path.read_text(encoding="utf-8"))
    resumo = {}
    for chave, valor in db.items():
        if isinstance(valor, dict):
            resumo[chave] = valor.get("status", "REGISTRADO")
        else:
            resumo[chave] = type(valor).__name__
    print("ESTADO_VORTEX_DB | total_chaves:", len(resumo))
    for k, st in resumo.items():
        print(f" - {k}: {st}")
