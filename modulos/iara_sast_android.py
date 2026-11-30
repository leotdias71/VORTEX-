#!/data/data/com.termux/files/usr/bin/python3
import os
import re
import sys
import json
from datetime import datetime

REGRAS_IARA = [
    {
        "id": "IARA-SEC-001",
        "categoria": "Seguranca de Rede",
        "severidade": "CRITICAL",
        "descricao": "Trafego HTTP sem criptografia habilitado (Cleartext Traffic)",
        "padrao": re.compile(r'usesCleartextTraffic\s*=\s*["\']true["\']|http://(?!localhost|127\.0\.0\.1)', re.IGNORECASE)
    },
    {
        "id": "IARA-SEC-002",
        "categoria": "Exposicao de Segredos",
        "severidade": "CRITICAL",
        "descricao": "Possivel chave de API, Token Bearer ou credencial hardcoded",
        "padrao": re.compile(r'(api[_-]?key|secret[_-]?key|bearer\s+[a-zA-Z0-9\-\._~\+\/]+=*|AIza[0-9A-Za-z\-_]{35})', re.IGNORECASE)
    },
    {
        "id": "IARA-LGPD-001",
        "categoria": "Privacidade e Coleta Excessiva",
        "severidade": "HIGH",
        "descricao": "Permissao sensivel Android detectada (Localizacao Fina, Audio, Camera ou Contatos)",
        "padrao": re.compile(r'android\.permission\.(ACCESS_FINE_LOCATION|RECORD_AUDIO|CAMERA|READ_CONTACTS|READ_SMS)')
    },
    {
        "id": "IARA-SEC-003",
        "categoria": "Superficie de Ataque Android",
        "severidade": "HIGH",
        "descricao": "Componente Android exportado sem restricao explicita (android:exported=true)",
        "padrao": re.compile(r'android:exported\s*=\s*["\']true["\']', re.IGNORECASE)
    }
]

EXTENSOES_ALVO = {".xml", ".json", ".js", ".ts", ".tsx", ".java", ".kt", ".env", ".properties"}

def auditar_diretorio(target_dir):
    achados = []
    arquivos_lidos = 0
    for raiz, _, arquivos in os.walk(target_dir):
        if ".git" in raiz or "node_modules" in raiz:
            continue
        for nome in arquivos:
            _, ext = os.path.splitext(nome)
            if ext.lower() not in EXTENSOES_ALVO:
                continue
            caminho_completo = os.path.join(raiz, nome)
            arquivos_lidos += 1
            try:
                with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
                    for num_linha, linha in enumerate(f, start=1):
                        for regra in REGRAS_IARA:
                            if regra["padrao"].search(linha):
                                achados.append({
                                    "regra_id": regra["id"],
                                    "severidade": regra["severidade"],
                                    "categoria": regra["categoria"],
                                    "descricao": regra["descricao"],
                                    "arquivo": os.path.relpath(caminho_completo, target_dir),
                                    "linha": num_linha,
                                    "trecho": linha.strip()[:120]
                                })
            except Exception:
                continue
    return arquivos_lidos, achados

if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        print("[ERRO ARA/AOSTJ] Uso: python3 iara_sast_android.py <diretorio_alvo>")
        sys.exit(1)

    alvo = os.path.abspath(sys.argv[1])
    base_dir = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    db_file = os.path.join(base_dir, "vortex_db.json")

    total_arquivos, resultados = auditar_diretorio(alvo)
    criticos = sum(1 for r in resultados if r["severidade"] == "CRITICAL")
    status = "BLOCKED" if criticos > 0 else ("CLEAR" if total_arquivos > 0 else "NOT CHECKED")

    db_data = {}
    if os.path.exists(db_file):
        try:
            with open(db_file, "r", encoding="utf-8") as f:
                db_data = json.load(f)
        except Exception:
            db_data = {}

    db_data.setdefault("iara_sast_scans", []).append({
        "timestamp": datetime.now().isoformat(),
        "agente": "IARA_SAST_CLEANROOM",
        "alvo": alvo,
        "status": status,
        "arquivos_inspecionados": total_arquivos,
        "total_achados": len(resultados),
        "criticos": criticos,
        "detalhes": resultados[:50]
    })

    with open(db_file, "w", encoding="utf-8") as f:
        json.dump(db_data, f, indent=2, ensure_ascii=False)

    print(f"[IARA SAST] Status: {status} | Arquivos: {total_arquivos} | Achados: {len(resultados)} (Criticos: {criticos})")
