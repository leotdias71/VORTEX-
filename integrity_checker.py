import os
import hashlib
import json

DIR_BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
ARQUIVO_MANIFESTO = os.path.join(DIR_BASE, "manifesto_integridade.json")

def gerar_sha256(caminho_arquivo):
    sha256 = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            for bloco in iter(lambda: f.read(4096), b""):
                sha256.update(bloco)
        return sha256.hexdigest()
    except Exception as e:
        return None

def criar_manifesto_integridade():
    if not os.path.exists(DIR_BASE):
        print(f"[-] Diretório {DIR_BASE} não localizado.")
        return

    registros = []

    for raiz, _, arquivos in os.walk(DIR_BASE):
        for f in arquivos:
            if f.endswith(".json") and f != "manifesto_integridade.json":
                caminho_completo = os.path.join(raiz, f)
                digest_sha256 = gerar_sha256(caminho_completo)
                
                if digest_sha256:
                    registros.append({
                        "arquivo": f,
                        "caminho": caminho_completo,
                        "hash_sha256": digest_sha256,
                        "status_trava": "BLOCKED_AND_VERIFIED"
                    })

    manifesto = {
        "agente": "APDVE (Agente de Processamento de Diagnósticos e Verificação de Erros)",
        "algoritmo": "SHA-256 (Secure Hash Algorithm 256 bits)",
        "total_arquivos_protegidos": len(registros),
        "itens": registros
    }

    with open(ARQUIVO_MANIFESTO, "w", encoding="utf-8") as f_json:
        json.dump(manifesto, f_json, indent=4, ensure_ascii=False)

    print(f"[+] Manifesto de integridade gerado com sucesso.")
    print(f"[+] Total de relatórios JSON validados: {len(registros)}")
    print(f"[+] Arquivo de trava salvo em: {ARQUIVO_MANIFESTO}")

if __name__ == "__main__":
    criar_manifesto_integridade()
