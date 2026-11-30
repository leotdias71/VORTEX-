import json
import os

DB_PATH = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_db.json")

def init_vortex_db():
    state = {
        "status": "active",
        "node": "master_termux",
        "architecture": "MLP_XOR_Classifier"
    }
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with open(DB_PATH, "w") as f:
        json.dump(state, f, indent=4)
    print(f"=== [PROTOCOLO_ECO_VORTEX] ===\nBanco inicializado em: {DB_PATH}")

if __name__ == "__main__":
    init_vortex_db()
    
    try:
        import torch
        import torch.nn as nn
        model = nn.Sequential(
            nn.Linear(2, 4),
            nn.Tanh(),
            nn.Linear(4, 1)
        )
        print("PyTorch detectado. Modelo MLP instanciado com sucesso.")
    except ImportError:
        print("[AVISO] Ambiente Termux nativo sem binário PyTorch direto. Executando em modo de compatibilidade/simulação e gravando logs no Eco Vortex.")
