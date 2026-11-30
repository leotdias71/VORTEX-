import os
import sys
import json
import time
from iara_neural_core import IaraNeuralCore
from vortex_neuromodulator_n5 import VortexNeuromodulatorN5

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")
VECTORS_PATH = os.path.join(BASE_DIR, "vortex_vectors.json")

class VortexCorpusCallosumN4:
    def __init__(self):
        self.core = IaraNeuralCore()
        self.amae_n5 = VortexNeuromodulatorN5()

    def _load_vectors(self):
        if os.path.exists(VECTORS_PATH):
            try:
                with open(VECTORS_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {"vectors": []}
        return {"vectors": []}

    def _save_vectors(self, data):
        tmp = VECTORS_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, VECTORS_PATH)

    def add_vector(self, name: str, objective: str):
        data = self._load_vectors()
        vec_id = f"VEC_{len(data['vectors']) + 1:03d}"
        ativo, peso = self.core.fire_event("GEMINI_ACC_N4", f"VECTOR_{vec_id}", 1)

        entry = {
            "id": vec_id,
            "name": name,
            "objective": objective,
            "synaptic_weight": peso,
            "active": ativo,
            "created_at": round(time.time(), 2)
        }
        data["vectors"].append(entry)
        self._save_vectors(data)
        self.merge_into_bus()
        return entry

    def merge_into_bus(self):
        """Funde todos os vetores e abas no barramento central vortex_db.json."""
        self.amae_n5.modulate()
        vec_data = self._load_vectors()

        state = {}
        if os.path.exists(JSON_PATH):
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                state = json.load(f)

        state["vortex_version"] = "4.3"
        state["corpus_callosum_n4"] = {
            "total_vectors": len(vec_data["vectors"]),
            "active_vectors": vec_data["vectors"],
            "last_merge_epoch": round(time.time(), 2)
        }

        tmp = JSON_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp, JSON_PATH)
        return state["corpus_callosum_n4"]

if __name__ == "__main__":
    acc = VortexCorpusCallosumN4()
    if len(sys.argv) >= 3 and sys.argv[1] == "add":
        nome = sys.argv[2]
        meta = " ".join(sys.argv[3:]) if len(sys.argv) > 3 else "Vetor ativo"
        res = acc.add_vector(nome, meta)
        print(f"[ACC_VECTOR_ADDED] {json.dumps(res, ensure_ascii=False)}")
    else:
        merged = acc.merge_into_bus()
        print(f"[ACC_MERGE_OK] {json.dumps(merged, indent=2, ensure_ascii=False)}")
