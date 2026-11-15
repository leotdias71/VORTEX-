import re
import json
import os

# Caminhos dos arquivos no ambiente local
LOG_PATH = os.path.expandvars("$PREFIX/opt/sistema_comercial/relatorio_pe.log")
JSON_PATH = os.path.expandvars("$PREFIX/opt/sistema_comercial/relatorio_cvss.json")

# Base de dados local simplificada mapeada do GTFOBins (GTFO Binaries - projeto de binários Unix abusáveis)
BINARIOS_CRITICOS = {
    "bash": {"cvss": 9.8, "risco": "CRÍTICO", "vetor": "Execução de shell com privilégio elevado"},
    "find": {"cvss": 8.6, "risco": "ALTO", "vetor": "Execução de comandos via parâmetro -exec"},
    "python": {"cvss": 9.8, "risco": "CRÍTICO", "vetor": "Injeção de código arbitrário via módulo os"},
    "python3": {"cvss": 9.8, "risco": "CRÍTICO", "vetor": "Injeção de código arbitrário via módulo os"},
    "vim": {"cvss": 7.8, "risco": "ALTO", "vetor": "Escape do editor para shell interativo"},
    "nano": {"cvss": 7.8, "risco": "ALTO", "vetor": "Invocação de comandos de leitura/escrita no buffer"},
    "cp": {"cvss": 7.5, "risco": "MÉDIO", "vetor": "Sobrescrita de arquivos do sistema como /etc/shadow"},
    "nmap": {"cvss": 8.8, "risco": "ALTO", "vetor": "Execução de scripts Lua em modo interativo"}
}

def analisar_log():
    if not os.path.exists(LOG_PATH):
        print(f"[-] Erro: Arquivo de log não encontrado em {LOG_PATH}")
        return

    with open(LOG_PATH, "r") as f:
        conteudo = f.read()

    # Extração da seção SUID (Set User ID - bit de permissão que executa com privilégio do proprietário)
    suid_match = re.search(r"\[\+\] AUDITORIA DE BINÁRIOS SUID.*?\n\n", conteudo, re.DOTALL)
    if not suid_match:
        print("[-] Seção SUID não localizada no log.")
        return

    linhas = suid_match.group(0).splitlines()
    achados = []

    for linha in linhas:
        linha = linha.strip()
        if not linha or linha.startswith("[+]"):
            continue
        
        nome_binario = os.path.basename(linha)
        if nome_binario in BINARIOS_CRITICOS:
            info = BINARIOS_CRITICOS[nome_binario]
            achados.append({
                "caminho_completo": linha,
                "binario": nome_binario,
                "pontuacao_cvss": info["cvss"],
                "classificacao_risco": info["risco"],
                "vetor_exploracao": info["vetor"]
            })

    relatorio = {
        "agente_vortex": "AOSTJ (Agente de Operações de Segurança e Trava Judiciária)",
        "total_binarios_vulneraveis": len(achados),
        "vulnerabilidades_detectadas": achados
    }

    with open(JSON_PATH, "w") as f_json:
        json.dump(relatorio, f_json, indent=4)

    print(f"[+] Análise de risco concluída. Relatório salvo em: {JSON_PATH}")

if __name__ == "__main__":
    analisar_log()
