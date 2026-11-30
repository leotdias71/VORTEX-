import os
import sys
import time
import subprocess
from iara_neural_core import IaraNeuralCore
from vortex_neuromodulator_n5 import VortexNeuromodulatorN5

class VortexDaemon:
    def __init__(self):
        self.core = IaraNeuralCore()
        self.amae_n5 = VortexNeuromodulatorN5()

    def execute_tracked(self, source_agent: str, target_agent: str, command: str):
        """Executa comando no Termux, captura exit code ($?) e atualiza peso sinaptico."""
        self.amae_n5.modulate()
        start_t = time.time()
        proc = subprocess.run(command, shell=True)
        elapsed = round(time.time() - start_t, 3)

        signal = 1 if proc.returncode == 0 else -1
        ativo, peso = self.core.fire_event(source_agent, target_agent, signal)
        self.amae_n5.modulate()

        print(f"[DAEMON_TRACK] Exit={proc.returncode} | Tempo={elapsed}s | Sinal={signal:+d} | Peso={peso} | Ativo={ativo}")
        return proc.returncode

    def sleep_consolidation(self):
        """Executa poda sinaptica e recalibra N0/N5."""
        self.core.consolidate_sleep_cycle()
        mod = self.amae_n5.modulate()
        print(f"[DAEMON_SLEEP_OK] Poda concluida | Regime={mod['regime']} | Limiar={mod['threshold']}")

if __name__ == "__main__":
    daemon = VortexDaemon()
    if len(sys.argv) > 1 and sys.argv[1] == "--sleep":
        daemon.sleep_consolidation()
    elif len(sys.argv) > 2:
        cmd = " ".join(sys.argv[2:])
        sys.exit(daemon.execute_tracked("TERMUX_ARA", sys.argv[1], cmd))
    else:
        daemon.sleep_consolidation()
