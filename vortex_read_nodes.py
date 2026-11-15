#!/usr/bin/env python3
import os
import json

STATES_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial/states")

def list_and_read_nodes():
    if not os.path.exists(STATES_DIR):
        print(f"[ERRO] Diretório {STATES_DIR} não existe.")
        return

    files = [f for f in os.listdir(STATES_DIR) if f.startswith("ssn_") and f.endswith(".json")]
    print(f"[VORTEX AUDITORIA] Total de Nós Encontrados: {len(files)}\n" + "="*50)

    for file_name in files:
        file_path = os.path.join(STATES_DIR, file_name)
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            header = data.get("ssn_header", {})
            print(f"ID do Nó   : {header.get('node_id')}")
            print(f"Proprietário: {header.get('agent_owner')}")
            print(f"Checksum   : {header.get('checksum')[:16]}...")
            print(f"Arquivo    : {file_name}")
            print("-" * 50)

if __name__ == "__main__":
    list_and_read_nodes()
