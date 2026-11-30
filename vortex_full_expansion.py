import json
import os
from datetime import datetime

DB_PATH = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_db.json")

def expand_full_vortex_tree():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    try:
        with open(DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {"ecosystem": "Eco Vortex v4.1"}

    data["complete_semantic_tree_23_architectures"] = {
        "core_16_base": [
            "Perceptron", "MLP", "CNN", "ResNet", "Word Embeddings", 
            "RNN", "LSTM", "GRU", "Seq2Seq", "Attention", "Self-Attention", 
            "Transformer", "BERT", "GPT", "Mixture of Experts", "Mamba"
        ],
        "advanced_7_vision_ar_generative": [
            "Vision Transformer (ViT)", "GANs", "Diffusion Models", 
            "Graph Neural Networks (GNNs)", "PPO / RLHF", 
            "Neural Radiance Fields (NeRF)", "Normalizing Flows"
        ]
    }
    data["timestamp"] = datetime.now().isoformat()
    data["expansion_status"] = "FULLY_INTEGRATED_AND_MAPPED"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"[OK] Árvore semântica completa de 23 arquiteturas persistida em: {DB_PATH}")

if __name__ == "__main__":
    expand_full_vortex_tree()
