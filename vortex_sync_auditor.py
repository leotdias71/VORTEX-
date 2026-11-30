#!/usr/bin/env python3
import os, sys, json, time
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
sys.path.insert(0, str(BASE_DIR))

from vortex_state_healer import VortexStateHealer
from vortex_status_cli import build_status_report

ULTIMA_PERGUNTA_VIGENTE = (
    "Deseja executar BUILD python para acoplar o conector de offload assíncrono "
    "(vortex_colab_bridge.py) que despacha micro-batches pesados via Pipeline 1F1B "
    "do Termux para o Google Colab (Agente AEO - Nível 2) e sincroniza o retorno no vortex_db.json?"
)

def sync_and_audit(question_text=ULTIMA_PERGUNTA_VIGENTE):
    t0 = time.perf_counter()
    healer = VortexStateHealer(DB_PATH)
    heal_res = healer.heal_and_verify()

    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    db["ultima_pergunta_proposta"] = question_text
    db["handoff_metadata"] = {
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "source_node": "TERMUX_N3_N1",
        "protocol": "VORTEX_v4.1"
    }

    tmp = DB_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, DB_PATH)

    status_res = build_status_report()
    elapsed = round(max(1e-6, time.perf_counter() - t0), 6)

    return {
        "status": "HANDOFF_SYNC_OK",
        "elapsed_sec": elapsed,
        "healer": {
            "state_digest": heal_res.get("state_digest"),
            "reparos_realizados": heal_res.get("reparos_realizados", [])
        },
        "telemetria_resumo": {
            "step_global": status_res.get("step_global"),
            "mfu_telemetria": status_res.get("mfu_telemetria"),
            "moe_balanceamento": status_res.get("moe_balanceamento"),
            "ultimo_checkpoint": status_res.get("checkpoints_integridade", {}).get("ultimo_checkpoint")
        },
        "ultima_pergunta_proposta_registrada": db["ultima_pergunta_proposta"]
    }

if __name__ == "__main__":
    print(json.dumps(sync_and_audit(), indent=2, ensure_ascii=False))
