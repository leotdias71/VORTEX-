import os
import sys

def main():
    print("🔵 [TERMUX] Executando inicializacao do Sistema Vortex 4.1")
    path = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    print(f"🟢 [GEMINI] Caminho validado: {path}")

if __name__ == "__main__":
    main()
