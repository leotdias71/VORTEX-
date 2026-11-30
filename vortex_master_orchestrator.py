#!/usr/bin/env python3
import os, sys, json, time
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
sys.path.insert(0, str(BASE_DIR))

from vortex_engine_mesh import MemoryTelemetry, MasterStateCheckpointer, MoEAgentRouter, Pipeline1F1BScheduler
from vortex_colab_bridge import Colab1F1BBridge
from vortex_colab_worker import Colab1F1BWorker

def run_full_mesh_cycle(tags=None, workload_size=6):
    t_start = time.perf_counter()
    tags = tags or ["AUDIT", "SCAN", "COLAB"]

    # 1. Telemetria de Hardware Movel
    ram_mb = MemoryTelemetry.avail_mb()

    # 2. Roteamento Esparso MoE
    ckpt = MasterStateCheckpointer()
    ckpt.state.setdefault("router_stats", {"AC": 0, "APDVE": 0, "AOSTJ": 0, "AEO": 0, "ARA": 0})
    active_experts = MoEAgentRouter.route(tags, top_k=3)
    for exp in active_experts:
        ckpt.state["router_stats"][exp] = ckpt.state["router_stats"].get(exp, 0) + 1

    # 3. Execucao Local 1F1B + MFU
    scheduler = Pipeline1F1BScheduler(ckpt)
    local_metrics = scheduler.step(list(range(workload_size)), lambda x: 1.0 / (x + 1))

    # 4. Offload 1F1B Bridge -> Worker (se AEO ativo)
    offload_summary = {"status": "SKIPPED_LOCAL_ONLY"}
    if "AEO" in active_experts:
        bridge = Colab1F1BBridge(ckpt=ckpt)
        items = [{"id": i, "tags": tags} for i in range(workload_size)]
        disp = bridge.dispatch_microbatches(items, target_agent="AEO")
        worker = Colab1F1BWorker()
        sync_res = worker.process_queue_and_sync()
        offload_summary = {"dispatched": disp["dispatched_count"], "sync": sync_res}

    total_time = round(max(1e-6, time.perf_counter() - t_start), 6)
    report = {
        "arquitetura": "Vortex v4.1 / IARA Mesh",
        "ram_disponivel_mb": ram_mb,
        "especialistas_moe": active_experts,
        "local_1f1b": local_metrics,
        "offload_1f1b": offload_summary,
        "tempo_total_ciclo_seg": total_time
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    cli_tags = [a.upper() for a in sys.argv[1:]] if len(sys.argv) > 1 else ["AUDIT", "SCAN", "COLAB"]
    run_full_mesh_cycle(tags=cli_tags)
