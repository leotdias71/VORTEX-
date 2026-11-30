#!/usr/bin/env python3
import os, json
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
RETURN_PATH = BASE_DIR / "colab_1f1b_sync_return.json"

def build_status_report():
    if not DB_PATH.exists():
        return {"status": "DB_NOT_FOUND", "path": str(DB_PATH)}

    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    mfu_hist = db.get("mfu_historico", [])
    mfu_summary = {
        "amostras": len(mfu_hist),
        "ultimo_pct": mfu_hist[-1] if mfu_hist else 0.0,
        "media_pct": round(sum(mfu_hist) / len(mfu_hist), 2) if mfu_hist else 0.0,
        "maximo_pct": max(mfu_hist) if mfu_hist else 0.0,
        "recentes": mfu_hist[-10:]
    }

    router_stats = db.get("router_stats", {})
    total_routes = sum(router_stats.values())
    balance_pct = {
        k: round((v / total_routes) * 100.0, 2) if total_routes > 0 else 0.0
        for k, v in router_stats.items()
    }

    ckpts = db.get("checkpoints", [])
    valid_hashes = [c for c in ckpts if isinstance(c, dict) and len(str(c.get("hash", ""))) >= 8]

    colab_return_info = None
    if RETURN_PATH.exists():
        try:
            ret = json.loads(RETURN_PATH.read_text(encoding="utf-8"))
            colab_return_info = {
                "sync_hash": ret.get("sync_hash"),
                "worker_agent": ret.get("worker_agent"),
                "total_items_audited": ret.get("total_items_audited"),
                "elapsed_sec": ret.get("elapsed_sec")
            }
        except Exception as exc:
            colab_return_info = {"error": str(exc)}

    return {
        "sistema": db.get("sistema", "Vortex"),
        "versao": db.get("versao", "4.1"),
        "step_global": db.get("step_global", 0),
        "mfu_telemetria": mfu_summary,
        "moe_balanceamento": {
            "contagens": router_stats,
            "distribuicao_pct": balance_pct
        },
        "checkpoints_integridade": {
            "total_registrados": len(ckpts),
            "hashes_validos": len(valid_hashes),
            "ultimo_checkpoint": ckpts[-1] if ckpts else None
        },
        "acumuladores": db.get("sharded_accumulators", {}),
        "ultimo_retorno_colab": colab_return_info
    }

if __name__ == "__main__":
    print(json.dumps(build_status_report(), indent=2, ensure_ascii=False))
