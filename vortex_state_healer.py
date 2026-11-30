#!/usr/bin/env python3
import os, json, time, hashlib
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
DB_PATH = Path(PREFIX) / "opt" / "sistema_comercial" / "vortex_db.json"

SCHEMA_DEFAULTS = {
    "sistema": "Vortex",
    "versao": "4.1",
    "step_global": 0,
    "mfu_historico": [],
    "checkpoints": [],
    "sharded_accumulators": {},
    "router_stats": {"AC": 0, "APDVE": 0, "AOSTJ": 0, "AEO": 0, "ARA": 0},
    "colab_offload_queue": []
}

class VortexStateHealer:
    def __init__(self, db_path=DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def _compute_state_digest(self, state_obj):
        clean_copy = {k: v for k, v in state_obj.items() if k != "integridade_healer"}
        raw = json.dumps(clean_copy, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:12]

    def heal_and_verify(self):
        t0 = time.perf_counter()
        repairs = []

        if not self.db_path.exists():
            healed = dict(SCHEMA_DEFAULTS)
            healed["router_stats"] = dict(SCHEMA_DEFAULTS["router_stats"])
            repairs.append("DB_INEXISTENTE_INICIALIZADO_DO_ZERO")
        else:
            try:
                loaded = json.loads(self.db_path.read_text(encoding="utf-8"))
                if not isinstance(loaded, dict):
                    loaded = dict(SCHEMA_DEFAULTS)
                    repairs.append("RAIZ_CORROMPIDA_RECONSTRUIDA")
            except Exception as exc:
                backup_corrupt = self.db_path.with_suffix(f".corrupt_{int(time.time())}.bak")
                self.db_path.replace(backup_corrupt)
                loaded = dict(SCHEMA_DEFAULTS)
                repairs.append(f"JSON_INVALIDO_ISOLADO_EM_{backup_corrupt.name}: {exc}")

            for k, default_val in SCHEMA_DEFAULTS.items():
                if k not in loaded or not isinstance(loaded[k], type(default_val)):
                    loaded[k] = dict(default_val) if isinstance(default_val, dict) else (list(default_val) if isinstance(default_val, list) else default_val)
                    repairs.append(f"CHAVE_REPARADA:{k}")
                elif isinstance(default_val, dict):
                    for dk, dv in default_val.items():
                        if dk not in loaded[k]:
                            loaded[k][dk] = dv
                            repairs.append(f"SUBCHAVE_REPARADA:{k}.{dk}")

            # Saneia lista de checkpoints (remove entradas nao-dict ou sem hash)
            valid_ckpts = []
            for idx, item in enumerate(loaded.get("checkpoints", []), start=1):
                if isinstance(item, dict) and item.get("hash"):
                    valid_ckpts.append({
                        "step": int(item.get("step", idx)),
                        "ts": str(item.get("ts", time.strftime("%Y-%m-%dT%H:%M:%S"))),
                        "hash": str(item["hash"])[:12]
                    })
                else:
                    repairs.append(f"CHECKPOINT_ORFAO_REMOVIDO_IDX_{idx}")
            loaded["checkpoints"] = valid_ckpts[-20:]
            healed = loaded

        digest = self._compute_state_digest(healed)
        healed["integridade_healer"] = {
            "last_heal_ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "state_digest": digest,
            "repairs_applied": repairs
        }

        tmp_file = self.db_path.with_suffix(".tmp")
        tmp_file.write_text(json.dumps(healed, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp_file, self.db_path)

        elapsed = round(max(1e-6, time.perf_counter() - t0), 6)
        return {
            "status": "HEALED_AND_VERIFIED",
            "db_path": str(self.db_path),
            "step_global": healed["step_global"],
            "checkpoints_validos": len(healed["checkpoints"]),
            "state_digest": digest,
            "reparos_realizados": repairs,
            "elapsed_sec": elapsed
        }

if __name__ == "__main__":
    healer = VortexStateHealer()
    print(json.dumps(healer.heal_and_verify(), indent=2, ensure_ascii=False))
