import os
import sys
import json
import subprocess

PATH_BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
SCRIPTS_DIR = os.path.join(PATH_BASE, "scripts")
VORTEX_RAW_DIR = os.path.join(PATH_BASE, "vortex_buffers", "raw")

class EcosystemOrchestrator:
    def __init__(self):
        os.makedirs(VORTEX_RAW_DIR, exist_ok=True)
        os.makedirs(SCRIPTS_DIR, exist_ok=True)

    def trigger_termux_pipeline(self):
        pipeline_script = os.path.join(SCRIPTS_DIR, "vortex_pipeline.sh")
        if os.path.exists(pipeline_script):
            print("[ORCHESTRATOR] Executando pipeline de buffers no Termux...")
            subprocess.run(["bash", pipeline_script], check=True)
        else:
            print(f"[ERROR] Script nao encontrado: {pipeline_script}")

    def ingest_payload(self, payload_id, content, is_log=False):
        filename = f"{payload_id}.log" if is_log else f"{payload_id}.json"
        filepath = os.path.join(VORTEX_RAW_DIR, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"[INJECTION] Payload gravado no buffer raw: {filepath}")
        self.trigger_termux_pipeline()

if __name__ == "__main__":
    orchestrator = EcosystemOrchestrator()
    orchestrator.ingest_payload("SYS_LOG_001", "INFO: Kernel execution OK. Path verified $PREFIX/opt/sistema_comercial/", is_log=True)
