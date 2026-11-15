import os
import subprocess
import sys
import json
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"

def show_banner():
    os.system("clear")
    print("=" * 60)
    print("   SISTEMA VORTEX V4.1 — GEMINI 4 H2 (CENTRAL INTEGRADA)   ")
    print("=" * 60)
    print(" [1] Simulação de Registradores (Gated DeltaNet)")
    print(" [2] Simulação da ULA (Soma Vetorial)")
    print(" [3] Decodificador RISC-V (RV32I)")
    print(" [4] Telemetria de Nó H4 (Gemini 4 Hidrogênio)")
    print(" [5] Escâner de Portas TCP + Banner Grabbing (Red Team)")
    print(" [6] Planejador de Missões AI Hunter")
    print(" [7] Inspecionar Código dos Módulos (Viewer)")
    print(" [8] Sincronizar Estado Global (SYNC)")
    print(" [9] Gerar Backup (.tar.gz)")
    print(" [0] Sair")
    print("-" * 60)

def run_hydrogen_telemetry():
    print("\n[VORTEX H4] Acionando Telemetria de Alta Densidade (Gemini 4 Hidrogênio)...")
    telemetry_state = {
        "node_id": "VORTEX-H2-CORE-4",
        "timestamp": str(datetime.now()),
        "status": "ACTIVE_OPTIMIZED",
        "efficiency": "99.2%",
        "security": "RESTRICTED_700_600"
    }
    path = os.path.join(TARGET_DIR, "vortex_hydrogen_telemetry.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(telemetry_state, f, indent=4)
    print(json.dumps(telemetry_state, indent=4))
    print(f"\n[OK] Estado H4 sincronizado e gravado com sucesso.")

def main():
    while True:
        show_banner()
        choice = input("Selecione uma opção [0-9]: ").strip()
        scripts = {
            "1": "delta_register_sim.py",
            "2": "delta_alu_sim.py",
            "3": "delta_riscv_decoder.py",
            "6": "vortex_ai_hunter_core.py",
            "7": "vortex_viewer.py",
            "8": "vortex_sync_manager.py",
            "9": "vortex_packager.py"
        }
        
        if choice in scripts:
            script_path = os.path.join(TARGET_DIR, scripts[choice])
            if os.path.exists(script_path):
                print(f"\n[Executando] {scripts[choice]}...\n")
                subprocess.run(["python3", script_path])
            else:
                print(f"\n[Aviso] Módulo não encontrado.")
            input("\nPressione ENTER para voltar ao menu...")
        elif choice == "4":
            run_hydrogen_telemetry()
            input("\nPressione ENTER para voltar ao menu...")
        elif choice == "5":
            subprocess.run(["python3", os.path.join(TARGET_DIR, "vortex_port_scanner.py")])
            input("\nPressione ENTER para voltar ao menu tabular...")
        elif choice == "0":
            print("\nEncerrando Central Vortex.")
            sys.exit(0)
        else:
            print("\n[Erro] Opção inválida.")
            input("\nPressione ENTER para continuar...")

if __name__ == "__main__":
    main()
