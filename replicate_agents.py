import os
import json

base_path = os.path.expandenv("$PREFIX/opt/sistema_comercial")
os.makedirs(base_path, exist_ok=True)

# Definição dos Agentes e Suas Funções Defensivas
agents_manifest = {
    "Nivel_4_Gemini": {"funcao": "Orquestração Global e Validação Arquitetural"},
    "Nivel_3_APDVE": {"funcao": "Diagnóstico de logs e análise de erros de terminal"},
    "Nivel_3_AC_AOSTJ": {"funcao": "Controle de Acesso e Auditoria de Segurança Local"},
    "Nivel_2_AEO": {"funcao": "Otimização de rotinas e scripts Python/Colab"},
    "Nivel_1_ARA": {"funcao": "Varredura local de integridade e checagem de arquivos"}
}

manifest_file = os.path.join(base_path, "agents_manifest.json")
with open(manifest_file, "w") as f:
    json.dump(agents_manifest, f, indent=4)

print(f"[VORTEX] Manifesto de Agentes replicado em: {manifest_file}")
