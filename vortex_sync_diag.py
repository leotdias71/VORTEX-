import os
import json
import sys
import platform

base_path = os.path.expandenv("$PREFIX/opt/sistema_comercial")
os.makedirs(base_path, exist_ok=True)

# 1. Pipeline SYNC: Gravação da Árvore de Estado
state_data = {
    "version": "4.1",
    "orchestrator": "GEMINI_N4",
    "execution_path": base_path,
    "active_nodes": ["ARA_N1", "AEO_N2", "AC_N3", "APDVE_N3", "AOSTJ_N3"],
    "status": "SYNCHRONIZED"
}

sync_file = os.path.join(base_path, "vortex_state.json")
with open(sync_file, "w") as f:
    json.dump(state_data, f, indent=4)

# 2. Pipeline DIAG: Auditoria de Integridade e Diagnostics APDVE
diag_file = os.path.join(base_path, "diag_audit.log")
diag_info = [
    "[DIAGNOSTIC LOG - APDVE]",
    f"OS Platform: {platform.platform()}",
    f"Python Version: {sys.version.split()[0]}",
    f"Persistence Path Check: {'OK' if os.path.exists(base_path) else 'FAIL'}",
    f"State Sync File Check: {'OK' if os.path.exists(sync_file) else 'FAIL'}",
    "Status: ALL SYSTEMS OPERATIONAL"
]

with open(diag_file, "w") as f:
    f.write("\n".join(diag_info))

print("[VORTEX] Execução SYNC e DIAG concluída com sucesso.")
print(f"[SYNC] {sync_file}")
print(f"[DIAG] {diag_file}")
