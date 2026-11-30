import os
import json
import time
import shutil
from iara_neural_core import IaraNeuralCore
from vortex_synapse_bridge import VortexSynapseBridge

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")

class VortexHomeostasisN0:
    def __init__(self, ram_critical_pct=85.0, disk_min_mb=500.0):
        self.ram_critical_pct = ram_critical_pct
        self.disk_min_mb = disk_min_mb
        self.core = IaraNeuralCore()
        self.bridge = VortexSynapseBridge()

    def read_memory_pressure(self):
        meminfo = {}
        try:
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        meminfo[parts[0].rstrip(":")] = int(parts[1])
            total = meminfo.get("MemTotal", 1)
            available = meminfo.get("MemAvailable", meminfo.get("MemFree", 0))
            used_pct = ((total - available) / total) * 100.0
            return round(used_pct, 2), round(available / 1024.0, 1)
        except Exception:
            return 0.0, 0.0

    def read_disk_free_mb(self):
        usage = shutil.disk_usage(BASE_DIR)
        return round(usage.free / (1024 * 1024), 1)

    def pulse(self):
        ram_used_pct, ram_avail_mb = self.read_memory_pressure()
        disk_free_mb = self.read_disk_free_mb()
        load_1m = round(os.getloadavg()[0], 2) if hasattr(os, "getloadavg") else 0.0

        status = "HOMEOSTASIS_OK"
        actions = []

        # Reflexo Autonômico 1: Pressão de RAM -> Induzir Poda Sináptica (Sono) e inibir cargas pesadas
        if ram_used_pct >= self.ram_critical_pct:
            status = "STRESS_HIGH_RAM"
            self.core.consolidate_sleep_cycle()
            self.core.fire_event("TERMUX_AHA_N0", "TERMUX_ARA", -1)
            actions.append("SLEEP_CYCLE_FORCED")
            actions.append("INHIBITED_LEVEL_1_ARA")
        else:
            self.core.fire_event("TERMUX_AHA_N0", "TERMUX_AC", 1)

        # Reflexo Autonômico 2: Espaço em disco crítico
        if disk_free_mb < self.disk_min_mb:
            status = "STRESS_LOW_DISK"
            actions.append("ALERT_DISK_CLEANUP_REQUIRED")

        state = self.bridge.export_state_json()
        state["level_0_autonomic"] = {
            "status": status,
            "ram_used_pct": ram_used_pct,
            "ram_available_mb": ram_avail_mb,
            "disk_free_mb": disk_free_mb,
            "cpu_load_1m": load_1m,
            "reflex_actions": actions,
            "timestamp": round(time.time(), 2)
        }

        tmp_path = JSON_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, JSON_PATH)

        return state["level_0_autonomic"]

if __name__ == "__main__":
    aha = VortexHomeostasisN0()
    telemetry = aha.pulse()
    print(f"[AHA_N0_PULSE] {json.dumps(telemetry)}")
