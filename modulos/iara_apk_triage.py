#!/data/data/com.termux/files/usr/bin/python3
import os
import re
import sys
import json
import zipfile
from datetime import datetime

PADROES_APK = [
    {
        "id": "IARA-APK-001",
        "severidade": "CRITICAL",
        "descricao": "Possivel chave de API, token ou credencial exposta em string interna",
        "regex": re.compile(r'(AIza[0-9A-Za-z\-_]{35}|sk-[a-zA-Z0-9]{20,}|bearer\s+[a-zA-Z0-9\-\._~\+\/]+=*)', re.IGNORECASE)
    },
    {
        "id": "IARA-APK-002",
        "severidade": "HIGH",
        "descricao": "Endpoint HTTP nao criptografado (excluindo localhost/127.0.0.1)",
        "regex": re.compile(r'http://(?!localhost|127\.0\.0\.1)[a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}', re.IGNORECASE)
    },
    {
        "id": "IARA-APK-003",
        "severidade": "HIGH",
        "descricao": "Referencia a permissao sensivel Android detectada em string interna",
        "regex": re.compile(r'android\.permission\.(ACCESS_FINE_LOCATION|RECORD_AUDIO|CAMERA|READ_CONTACTS|READ_SMS)')
    }
]

def auditar_apk(caminho_apk):
    achados = []
    entradas = []
    dex_count = 0
    tem_manifest = False

    with zipfile.ZipFile(caminho_apk, "r") as zf:
        entradas = zf.namelist()
        tem_manifest = "AndroidManifest.xml" in entradas
        dex_count = sum(1 for n in entradas if n.endswith(".dex"))

        for nome in entradas:
            if not nome.endswith((".dex", ".json", ".xml", ".properties", ".txt", ".js")):
                continue
            try:
                raw_bytes = zf.read(nome)
                texto = raw_bytes.decode("utf-8", errors="ignore")
                if not texto:
                    continue
                for p in PADROES_APK:
                    match = p["regex"].search(texto)
                    if match:
                        achados.append({
                            "regra_id": p["id"],
                            "severidade": p["severidade"],
                            "descricao": p["descricao"],
                            "entrada_zip": nome,
                            "amostra": match.group(0)[:100]
                        })
            except Exception:
                continue

    return {
        "total_entradas": len(entradas),
        "tem_android_manifest": tem_manifest,
        "arquivos_dex": dex_count,
        "achados": achados[:50],
        "total_achados": len(achados)
    }

if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
        print("[ERRO ARA/AOSTJ] Uso: python3 iara_apk_triage.py <caminho_arquivo.apk>")
        sys.exit(1)

    apk_path = os.path.abspath(sys.argv[1])
    base_dir = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    db_file = os.path.join(base_dir, "vortex_db.json")

    resumo = auditar_apk(apk_path)
    criticos = sum(1 for a in resumo["achados"] if a["severidade"] == "CRITICAL")
    status = "BLOCKED" if criticos > 0 else ("CLEAR" if resumo["total_entradas"] > 0 else "NOT CHECKED")

    db_data = {}
    if os.path.exists(db_file):
        try:
            with open(db_file, "r", encoding="utf-8") as f:
                db_data = json.load(f)
        except Exception:
            db_data = {}

    db_data.setdefault("iara_apk_scans", []).append({
        "timestamp": datetime.now().isoformat(),
        "agente": "IARA_APK_TRIAGE_N1",
        "arquivo_apk": apk_path,
        "status": status,
        "criticos": criticos,
        "metricas": {
            "total_entradas": resumo["total_entradas"],
            "tem_android_manifest": resumo["tem_android_manifest"],
            "arquivos_dex": resumo["arquivos_dex"],
            "total_achados": resumo["total_achados"]
        },
        "achados": resumo["achados"]
    })

    with open(db_file, "w", encoding="utf-8") as f:
        json.dump(db_data, f, indent=2, ensure_ascii=False)

    print(f"[IARA APK TRIAGE] Status: {status} | DEX: {resumo['arquivos_dex']} | Achados: {resumo['total_achados']} (Criticos: {criticos})")
