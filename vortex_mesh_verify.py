#!/usr/bin/env python3
import os, json, py_compile
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"

MODULES = [
    "vortex_engine_mesh.py",
    "vortex_colab_bridge.py",
    "vortex_colab_worker.py",
    "vortex_master_orchestrator.py",
    "vortex_status_cli.py",
    "vortex_state_healer.py"
]

def verify_mesh():
    report = {"base_dir": str(BASE_DIR), "modulos": {}, "db_presente": DB_PATH.exists()}
    for name in MODULES:
        fpath = BASE_DIR / name
        if not fpath.exists():
            report["modulos"][name] = "AUSENTE"
            continue
        try:
            py_compile.compile(str(fpath), doraise=True)
            report["modulos"][name] = "OK_COMPILADO"
        except py_compile.PyCompileError as exc:
            report["modulos"][name] = f"ERRO_SINTAXE: {exc.msg}"

    if DB_PATH.exists():
        try:
            db = json.loads(DB_PATH.read_text(encoding="utf-8"))
            report["step_global"] = db.get("step_global", 0)
            report["checkpoints_count"] = len(db.get("checkpoints", []))
        except Exception as exc:
            report["db_erro"] = str(exc)

    return report

if __name__ == "__main__":
    print(json.dumps(verify_mesh(), indent=2, ensure_ascii=False))
