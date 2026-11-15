import os
import json
import math
import time

PATH_BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
BUFFER_DIR = os.path.join(PATH_BASE, "vortex_buffers")
VORTEX_STATE_FILE = os.path.join(PATH_BASE, "vortex_matrix.json")

class VortexEngine:
    def __init__(self, threshold=0.7071):
        self.threshold = threshold
        self.hierarchy = {
            "Level_4": "RAIZ",
            "Level_3": ["APDVE", "AC", "AOSTJ"],
            "Level_2": "AEO",
            "Level_1": "ARA"
        }
        os.makedirs(BUFFER_DIR, exist_ok=True)

    def calculate_relevance(self, input_vector, context_vector):
        dot = sum(a * b for a, b in zip(input_vector, context_vector))
        norm_a = math.sqrt(sum(a * a for a in input_vector))
        norm_b = math.sqrt(sum(b * b for b in context_vector))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)
