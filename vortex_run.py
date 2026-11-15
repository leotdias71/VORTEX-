import sys
import os

def initialize_engine():
    target_path = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    print(f"[VORTEX_ENGINE] Inicializando ambiente em: {target_path}")
    print("[VORTEX_ENGINE] Sistema pronto para receber diretrizes em linguagem natural.")

if __name__ == "__main__":
    initialize_engine()
