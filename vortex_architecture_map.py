import os
import json

base_dir = os.path.expandenv("$PREFIX/opt/sistema_comercial")
os.makedirs(base_dir, exist_ok=True)

architecture_spec = {
    "framework_name": "Vortex v4.1",
    "standard": "NIST SP 800-115 / Technical Information Security Assessment",
    "storage_path": base_dir,
    "agents": {
        "N4_Gemini": "Orquestração global e síntese de relatórios",
        "N3_AC_AOSTJ": "Verificação de permissões e controle de acesso local",
        "N3_APDVE": "Diagnóstico de erros de execução e parse de logs",
        "N2_AEO": "Otimização de rotinas e processamento em lote",
        "N1_ARA": "Mapeamento local de arquivos e integridade de diretórios"
    },
    "monetization_readiness": {
        "audit_reporting": True,
        "config_hardening": True,
        "compliance_check": True
    }
}

spec_file = os.path.join(base_dir, "architecture_spec.json")
with open(spec_file, "w") as f:
    json.dump(architecture_spec, f, indent=4)

print(f"[VORTEX] Mapeamento de Arquitetura salvo em: {spec_file}")
