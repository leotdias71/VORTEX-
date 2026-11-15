import os

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"

def show_module_content():
    print("=" * 60)
    print("       INSPETOR DE MÓDULOS DO ECOSSISTEMA VORTEX       ")
    print("=" * 60)
    files = [f for f in os.listdir(TARGET_DIR) if f.endswith(".py")]
    for idx, f in enumerate(files, 1):
        print(f" [{idx}] {f}")
    print("--------------------------------------------------")
    choice = input("Selecione o número do arquivo para visualizar o resumo: ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(files):
            target_file = os.path.join(TARGET_DIR, files[idx])
            print(f"\n--- Conteúdo de {files[idx]} ---")
            with open(target_file, "r", encoding="utf-8") as file:
                lines = file.readlines()
                for line in lines[:15]: # Exibe as primeiras 15 linhas
                    print(line, end="")
            print("\n[Fim da prévia]")
        else:
            print("[Erro] Índice inválido.")
    except ValueError:
        print("[Erro] Entrada inválida.")

if __name__ == "__main__":
    show_module_content()
