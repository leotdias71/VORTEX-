#!/usr/bin/env python3
import os, json, time, hashlib
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
DB_PATH = Path(PREFIX) / "opt" / "sistema_comercial" / "vortex_db.json"

class MemoryTelemetry:
    @staticmethod
    def avail_mb():
        try:
            for l in Path("/proc/meminfo").open():
                if l.startswith("MemAvailable:"): return round(int(l.split()[1]) / 1024.0, 2)
        except Exception: pass
        return 1024.0

    @classmethod
    def microbatch_size(cls, n, cost=2.5):
        return min(n, max(1, int((cls.avail_mb() * 0.25) // cost)))

class MasterStateCheckpointer:
    def __init__(self, path=DB_PATH):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.state = json.loads(path.read_text("utf-8")) if path.exists() else {
            "sistema": "Vortex", "versao": "4.1", "step_global": 0,
            "mfu_historico": [], "checkpoints": [], "sharded_accumulators": {},
            "router_stats": {"AC": 0, "APDVE": 0, "AOSTJ": 0, "AEO": 0, "ARA": 0}
        }

    def save(self, delta):
        self.state["step_global"] += 1
        for k, v in delta.items():
            prev = self.state["sharded_accumulators"].get(k, 0.0)
            self.state["sharded_accumulators"][k] = round(prev + v, 6) if isinstance(v, (int, float)) else v
        h = hashlib.sha256(json.dumps(self.state, sort_keys=True).encode()).hexdigest()[:12]
        self.state["checkpoints"] = (self.state["checkpoints"] + [{"step": self.state["step_global"], "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "hash": h}])[-20:]
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, indent=2, ensure_ascii=False), "utf-8")
        os.replace(tmp, self.path)
        return h

class MoEAgentRouter:
    @staticmethod
    def route(tags, top_k=2):
        t = {x.upper() for x in tags}
        s = [k for k, v in [("APDVE", {"LOG","ERRO","DIAG","PRINT"}), ("AC", {"AUTH","PERMISSAO","ACESSO"}), ("AOSTJ", {"AUDIT","COMPLIANCE","HEADERS","VULN"}), ("AEO", {"ML","HEAVY","COLAB","COMPILE"}), ("ARA", {"SCAN","RECON","VARREDURA"})] if t & v]
        return (s or ["ARA"])[:top_k]

class Pipeline1F1BScheduler:
    def __init__(self, ckpt): self.ckpt = ckpt
    def step(self, work, fn):
        t0, n = time.perf_counter(), len(work)
        mb = MemoryTelemetry.microbatch_size(n)
        batches = [work[i:i+mb] for i in range(0, n, mb)]
        t_comp, score = 0.0, 0.0
        for b in batches:
            tf = time.perf_counter()
            score += (sum(fn(x) for x in b) / len(b)) / len(batches)
            t_comp += time.perf_counter() - tf
        mfu = round(min(1.0, t_comp / max(1e-6, time.perf_counter() - t0)) * 100.0, 2)
        self.ckpt.state["mfu_historico"] = (self.ckpt.state["mfu_historico"] + [mfu])[-50:]
        h = self.ckpt.save({"ultimo_score_batch": score, "itens_processados": n})
        return {"step": self.ckpt.state["step_global"], "ram_mb": MemoryTelemetry.avail_mb(), "micro_batch": mb, "mfu_pct": mfu, "hash": h}

if __name__ == "__main__":
    c = MasterStateCheckpointer()
c.state.setdefault("router_stats", {"AC": 0, "APDVE": 0, "AOSTJ": 0, "AEO": 0, "ARA": 0})
    exps = MoEAgentRouter.route(["AUDIT", "SCAN"])
    for e in exps: c.state["router_stats"][e] = c.state["router_stats"].get(e, 0) + 1
    res = Pipeline1F1BScheduler(c).step(list(range(8)), lambda x: 1.0 / (x + 1))
    res["moe"] = exps
    print(json.dumps(res, indent=2))
