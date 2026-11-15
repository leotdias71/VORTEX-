import os, json, datetime

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
EXPANDED_DB = os.path.join(TARGET_DIR, "vortex_expanded_db.json")

def gerar_grafo_expandido():
    print("=== [VORTEX v4.1] COMPILANDO GRAFO DE NÓS EXPANDIDOS ===")
    grafo_total = {
        "timestamp_compilacao": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "versao": "4.1-ULTRA",
        "protocolo_pendencias": "ATIVO (Zero Omissão)",
        "vertices": {
            "nivel_0_kernel": {"status": "ATIVO", "funcao": "Sensores e Hardware Local"},
            "nivel_1_ara": {"status": "OPERACIONAL", "funcao": "Execução Termux & Persistência"},
            "nivel_2_aeo": {"status": "CONFIGURADO", "funcao": "Processamento em Nuvem/Colab"},
            "nivel_3_apdve": {"status": "MAPEADO", "funcao": "Árvore Semântica e Diagnóstico"},
            "nivel_4_gemini": {"status": "ORQUESTRANDO", "funcao": "Inteligência e Decisão Global"},
            "nivel_5_synapse": {"status": "INTEGRADO", "funcao": "Sincronização Multi-Conta Workspace"},
            "nivel_6_transformer": {"status": "STANDBY", "funcao": "Automodificação de Código"}
        }
    }
    
    with open(EXPANDED_DB, "w", encoding="utf-8") as f:
        json.dump(grafo_total, f, indent=2, ensure_ascii=False)
        
    print(f"=== [SUCESSO] Grafo expandido de 6 níveis gravado em {EXPANDED_DB} ===")

if __name__ == "__main__":
    gerar_grafo_expandido()
