import os
import json
import time
from iara_neural_core import IaraNeuralCore

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "vortex_synapses.db")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")

DEFAULT_EDGES = [
    ("TERMUX_ARA", "TERMUX_APDVE", 1),
    ("TERMUX_APDVE", "GEMINI_ROOT", 1),
    ("TERMUX_AC", "COLAB_AEO", 0),
    ("TERMUX_AOSTJ", "TERMUX_AC", 1),
]

class VortexSynapseBridge:
    def __init__(self):
        self.core = IaraNeuralCore(db_path=DB_PATH)

    def bootstrap_topology(self):
        for src, dst, sig in DEFAULT_EDGES:
            self.core.fire_event(src, dst, sig)

    def export_state_json(self):
        cur = self.core.conn.cursor()
        cur.execute("SELECT source, target, weight, last_fired FROM synapses ORDER BY weight DESC")
        rows = cur.fetchall()

        routing_table = []
        for src, dst, weight, last_fired in rows:
            active = weight >= self.core.threshold
            priority = 1 if weight >= 0.80 else (2 if active else 3)
            routing_table.append({
                "source": src,
                "target": dst,
                "weight": round(weight, 4),
                "active": active,
                "priority_tier": priority,
                "last_fired": round(last_fired, 2)
            })

        state = {}
        if os.path.exists(JSON_PATH):
            try:
                with open(JSON_PATH, "r", encoding="utf-8") as f:
                    state = json.load(f)
            except (json.JSONDecodeError, OSError):
                state = {}

        state["vortex_version"] = "4.2"
        state["last_sync_epoch"] = round(time.time(), 2)
        state["synaptic_threshold"] = self.core.threshold
        state["neural_routing"] = routing_table

        tmp_path = JSON_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, JSON_PATH)
        return state

if __name__ == "__main__":
    bridge = VortexSynapseBridge()
    bridge.bootstrap_topology()
    synced = bridge.export_state_json()
    print(f"[VORTEX_SYNC_OK] Arestas ativas: {sum(1 for r in synced['neural_routing'] if r['active'])}/{len(synced['neural_routing'])}")
