import os
import json
import time
from iara_neural_core import IaraNeuralCore
from vortex_homeostasis_n0 import VortexHomeostasisN0

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")

class VortexNeuromodulatorN5:
    def __init__(self):
        self.aha_n0 = VortexHomeostasisN0()
        self.core = IaraNeuralCore()

    def modulate(self):
        telemetry = self.aha_n0.pulse()
        status = telemetry.get("status", "HOMEOSTASIS_OK")
        ram_pct = telemetry.get("ram_used_pct", 0.0)

        if status != "HOMEOSTASIS_OK" or ram_pct >= 80.0:
            regime = "NORADRENERGIC_ALERT"
            new_threshold = 0.50
            new_decay = 0.08
            self.core.fire_event("GEMINI_AMAE_N5", "TERMUX_AOSTJ", 1)
        else:
            regime = "CHOLINERGIC_PRECISION"
            new_threshold = 0.70
            new_decay = 0.015
            self.core.fire_event("GEMINI_AMAE_N5", "GEMINI_ROOT", 1)

        self.core.threshold = new_threshold
        self.core.decay = new_decay

        state = {}
        if os.path.exists(JSON_PATH):
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                state = json.load(f)

        state["vortex_version"] = "4.2"
        state["synaptic_threshold"] = new_threshold
        state["synaptic_decay"] = new_decay
        state["level_5_neuromodulation"] = {
            "regime": regime,
            "threshold": new_threshold,
            "decay": new_decay,
            "driven_by_n0_status": status,
            "timestamp": round(time.time(), 2)
        }

        tmp_path = JSON_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, JSON_PATH)

        return state["level_5_neuromodulation"]

if __name__ == "__main__":
    amae = VortexNeuromodulatorN5()
    mod_state = amae.modulate()
    print(f"[AMAE_N5_ACTIVE] {json.dumps(mod_state)}")
