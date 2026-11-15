import os
import sys

base_path = os.path.expandenv("$PREFIX/opt/sistema_comercial")

def show_menu():
    print("\n==========================================")
    print("      VORTEX v4.1 - CONTROL CENTER        ")
    print("==========================================")
    print("1. Executar V-SCAN (Scanner Nativo de Portas)")
    print("2. Executar V-ANALYZER (Análise Estática de Código)")
    print("3. Sincronizar Estado e Diagnóstico (SYNC/DIAG)")
    print("4. Sair")
    print("==========================================")

def main():
    while True:
        show_menu()
        choice = input("Selecione uma opção [1-4]: ").strip()
        
        if choice == "1":
            os.system(f"python3 {os.path.join(base_path, 'vortex_recon.py')}")
        elif choice == "2":
            os.system(f"python3 {os.path.join(base_path, 'vortex_analyzer.py')}")
        elif choice == "3":
            os.system(f"python3 {os.path.join(base_path, 'vortex_sync_diag.py')}")
        elif choice == "4":
            print("[VORTEX] Encerrando sessão do painel local.")
            sys.exit(0)
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    main()
