#!/usr/bin/env python3
import os
import json
import hashlib
import uuid
from datetime import datetime

class SemanticStateNode:
    def __init__(self, agent_owner="NIVEL_4_GEMINI", context_data=None):
        self.base_path = os.path.expandvars("$PREFIX/opt/sistema_comercial/states")
        os.makedirs(self.base_path, exist_ok=True)
        self.timestamp = datetime.utcnow().isoformat()
        self.agent_owner = agent_owner
        self.context_data = context_data or {}
        self.node_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{self.timestamp}-{self.agent_owner}"))
        self.semantic_checksum = hashlib.sha256(
            (json.dumps(self.context_data, sort_keys=True) + self.agent_owner).encode('utf-8')
        ).hexdigest()

    def compile_and_persist(self):
        payload = {
            "ssn_header": {
                "node_id": self.node_id,
                "timestamp": self.timestamp,
                "agent_owner": self.agent_owner,
                "checksum": self.semantic_checksum,
                "protocol": "VORTEX_V4.1_LOCAL_STANDALONE"
            },
            "payload_data": self.context_data,
            "persistence": {
                "target_directory": self.base_path,
                "status": "COMMITTED"
            }
        }
        file_path = os.path.join(self.base_path, f"ssn_{self.node_id[:8]}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        return file_path

if __name__ == "__main__":
    node = SemanticStateNode(
        agent_owner="NIVEL_4_GEMINI",
        context_data={"modulo": "SSN_CORE", "ambiente": "TERMUX_STANDALONE", "status": "ATIVO"}
    )
    caminho = node.compile_and_persist()
    print(f"[VORTEX] Nó SSN gerado com sucesso em:\n{caminho}")
