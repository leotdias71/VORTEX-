import os
import json
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"

def generate_markdown_report():
    print(f"[{datetime.now()}] [VORTEX REPORT] Gerando sumário de auditoria em Markdown...")
    
    # Carrega dados do último scan ou missão se existirem
    scan_file = os.path.join(TARGET_DIR, "vortex_advanced_scan_report.json")
    plan_file = os.path.join(TARGET_DIR, "active_scan_plan.json")
    
    scan_data = {}
    if os.path.exists(scan_file):
        with open(scan_file, "r", encoding="utf-8") as f:
            scan_data = json.load(f)
            
    markdown_content = f"""# RELATÓRIO DE AUDITORIA DE SEGURANÇA - VORTEX V4.1
**Data e Hora:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Ambiente:** Termux (Android - Soberano)
**Status do Sistema:** Operacional / Blindado (700/600)

---

## 1. Escopo da Missão
- **Alvo Analisado:** {scan_data.get('target', '127.0.0.1 (Local Lab)')}
- **Módulos Ativos:** Reconhecimento, Escaneamento TCP, Banner Grabbing e Telemetria de Infraestrutura.

## 2. Resultados e Descobertas
"""
    
    if "results" in scan_data:
        for item in scan_data["results"]:
            markdown_content += f"- **Porta {item['port']}:** Aberta\n  - *Assinatura / Banner:* `{item['banner']}`\n"
    else:
        markdown_content += "- Nenhuma varredura avançada recente registrada ou portas fechadas.\n"
        
    markdown_content += """
---
*Relatório gerado automaticamente pelo Agente de Auditoria Nível 3 (APDVE) do ecossistema Vortex.*
"""

    report_path = os.path.join(TARGET_DIR, "vortex_audit_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)
        
    print(f"[OK] Relatório Markdown compilado com sucesso em: {report_path}")

if __name__ == "__main__":
    generate_markdown_report()
