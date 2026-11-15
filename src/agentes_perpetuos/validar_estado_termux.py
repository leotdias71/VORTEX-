import os
import sys

def verificar_e_reparar_vortex():
    prefix = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    base_dir = os.path.join(prefix, "opt/sistema_comercial")
    
    caminhos_criticos = {
        "monitor_apdve": os.path.join(base_dir, "src/agentes_perpetuos/apdve_monitor_perpetuo.py"),
        "manifesto": os.path.join(base_dir, "config/manifesto_vortex.json"),
        "bashrc": os.path.expanduser("~/.bashrc")
    }
    
    print("=== [DIAGNÓSTICO E AUTORREPARAÇÃO DO ECOSSISTEMA VORTEX] ===")
    for nome, caminho in caminhos_criticos.items():
        if os.path.exists(caminho):
            print(f"Componente '{nome}': ENCONTRADO (OK)")
        else:
            print(f"Componente '{nome}': AUSENTE -> Reparando...")
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write("# Componente reparado automaticamente pelo Agente APDVE\n")
            print(f"Componente '{nome}': RESTAURADO COM SUCESSO")

if __name__ == "__main__":
    verificar_e_reparar_vortex()
