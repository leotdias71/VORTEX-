import os
import sqlite3
import math
import time

class IaraNeuralCore:
    def __init__(self, db_path="$PREFIX/opt/sistema_comercial/vortex_synapses.db", threshold=0.65, decay=0.02):
        resolved_path = os.path.expandvars(db_path)
        os.makedirs(os.path.dirname(resolved_path), exist_ok=True)
        self.conn = sqlite3.connect(resolved_path)
        self.threshold = threshold
        self.decay = decay
        self._init_topology()

    def _init_topology(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS synapses (
                    source TEXT,
                    target TEXT,
                    weight REAL,
                    last_fired REAL,
                    PRIMARY KEY (source, target)
                )
            """)

    def fire_event(self, source: str, target: str, signal: int):
        """
        signal: +1 (excitatório/sucesso), -1 (inibitório/erro), 0 (neutro)
        """
        now = time.time()
        cur = self.conn.cursor()
        cur.execute("SELECT weight, last_fired FROM synapses WHERE source=? AND target=?", (source, target))
        row = cur.fetchone()

        if row:
            w, last_t = row
            dt_hours = (now - last_t) / 3600.0
            w = w * math.exp(-self.decay * dt_hours) + (0.15 * signal)
        else:
            w = 0.5 + (0.15 * signal)

        w = max(-1.0, min(1.0, w))

        with self.conn:
            self.conn.execute(
                "REPLACE INTO synapses (source, target, weight, last_fired) VALUES (?, ?, ?, ?)",
                (source, target, w, now)
            )
        return w >= self.threshold, round(w, 4)

    def consolidate_sleep_cycle(self):
        """Poda sináptica: remove conexões fracas para manter esparsidade."""
        with self.conn:
            self.conn.execute("DELETE FROM synapses WHERE ABS(weight) < 0.15")

if __name__ == "__main__":
    core = IaraNeuralCore()
    ativo, peso = core.fire_event("TERMUX_ARA", "GEMINI_ROOT", 1)
    print(f"[IARA_CORE_OK] Ativo: {ativo} | Peso Sinaptico: {peso}")
