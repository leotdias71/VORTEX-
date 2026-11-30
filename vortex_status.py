#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import time
import subprocess
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
BL_PATH = BASE_DIR / "vortex_blacklist.json"
CG_PATH = BASE_DIR / "vortex_context_graph.json"
EXP_PATH = BASE_DIR / "vortex_colab_export.json"
THR_PATH = BASE_DIR / "vortex_calibrated_thresholds.json"


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    now_ts = time.time()

    ps_out = subprocess.run(["ps", "-ef"], capture_output=True, text=True)
    daemon_active = "vortex_realtime_correlator.py" in ps_out.stdout

    bl = _load(BL_PATH).get("blocked_ips", {})
    active_bans = sum(
        1 for v in bl.values()
        if isinstance(v, dict) and float(v.get("expires_epoch", 0)) > now_ts
    ) if isinstance(bl, dict) else 0

    db = _load(DB_PATH)
    incidents_n = len(db.get("security_incidents", [])) if isinstance(db.get("security_incidents"), list) else 0

    cg = _load(CG_PATH).get("context_graph", {}).get("causal_chain", [])
    chain_n = len(cg) if isinstance(cg, list) else 0

    pendencias = []
    if not EXP_PATH.exists():
        pendencias.append("EXPORT_COLAB")
    if not THR_PATH.exists():
        pendencias.append("THRESHOLDS_AEO")
    pend_str = ",".join(pendencias) if pendencias else "NENHUMA"

    print(f"1/5 DIR: {BASE_DIR}")
    print(f"2/5 DAEMON_CORRELATOR: {'ATIVO' if daemon_active else 'PARADO'}")
    print(f"3/5 IPS_BLOQUEADOS: {active_bans}")
    print(f"4/5 INCIDENTES: {incidents_n} | GRAFO_EVENTOS: {chain_n}")
    print(f"5/5 PENDENCIAS: {pend_str}")


if __name__ == "__main__":
    main()
