#!/usr/bin/env python3
"""
Verificador Reverso de Integridade: Decifragem AES-256-GCM + Auditoria SHA-256 em Cascata
Arquitetura: Vortex v4.1 | Caminho: $PREFIX/opt/sistema_comercial/
"""
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
CHAVE_PATH = BASE_DIR / "vortex_pipeline.key"
CANAL_AAD = b"VORTEX_AUDITORIA_UI_CASCADE"
CHUNK_SIZE = 65536
GENESIS_SEED = "0" * 64
DIRS_BLOQUEADOS = {".git", "__pycache__", "node_modules", "storage", "proc", "sys", "dev", ".cache", "tmp"}
MAX_TAMANHO_BYTES = 50 * 1024 * 1024

def decifrar_manifesto(caminho_enc: Path) -> dict:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if not CHAVE_PATH.exists():
        raise FileNotFoundError(f"Chave AES-256 não localizada em: {CHAVE_PATH}")
    if not caminho_enc.exists():
        raise FileNotFoundError(f"Manifesto cifrado não localizado em: {caminho_enc}")

    blob = caminho_enc.read_bytes()
    if len(blob) < 28:
        raise ValueError("Pacote cifrado corrompido (tamanho inferior a nonce + tag GCM).")

    nonce = blob[:12]
    ciphertext = blob[12:]
    chave = CHAVE_PATH.read_bytes()
    aesgcm = AESGCM(chave)
    dados_planos = aesgcm.decrypt(nonce, ciphertext, CANAL_AAD)
    return json.loads(dados_planos.decode("utf-8"))

def calcular_sha256(caminho: Path) -> str:
    hasher = hashlib.sha256()
    with caminho.open("rb") as f:
        while bloco := f.read(CHUNK_SIZE):
            hasher.update(bloco)
    return hasher.hexdigest()

def auditar_integridade():
    manifesto_enc = BASE_DIR / "manifesto_sha256_cascata.json.enc"
    manifesto_plain = BASE_DIR / "manifesto_sha256_cascata.json"

    try:
        manifesto = decifrar_manifesto(manifesto_enc)
        origem = "AES-256-GCM (AUTENTICADO)"
    except Exception as e:
        print(f"[AVISO AEAD] Falha ao decifrar pacote .enc ({e}). Lendo JSON local...")
        manifesto = json.loads(manifesto_plain.read_text(encoding="utf-8"))
        origem = "JSON_LOCAL_NAO_CIFRADO"

    raiz = Path(manifesto["diretorio_auditado"]).resolve()
    cadeia_esperada = {item["arquivo"]: item for item in manifesto["cadeia"]}
    divergencias = []

    hash_anterior = GENESIS_SEED
    arquivos_atuais = []

    for root, dirs, files in os.walk(raiz, topdown=True, followlinks=False):
        dirs[:] = sorted([
            d for d in dirs
            if d not in DIRS_BLOQUEADOS and not os.path.islink(os.path.join(root, d))
        ])
        for nome in sorted(files):
            p = Path(root) / nome
            if p == manifesto_plain or p == manifesto_enc:
                continue
            try:
                st = os.lstat(p)
                if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_TAMANHO_BYTES:
                    continue
                arquivos_atuais.append(p)
            except OSError:
                continue

    for p in arquivos_atuais:
        rel = str(p.relative_to(raiz))
        h_atual = calcular_sha256(p)

        comb = hashlib.sha256()
        comb.update(hash_anterior.encode("utf-8"))
        comb.update(h_atual.encode("utf-8"))
        comb.update(rel.encode("utf-8"))
        h_cascata = comb.hexdigest()

        if rel not in cadeia_esperada:
            divergencias.append(f"[NOVO/NÃO REGISTRADO] {rel}")
        elif cadeia_esperada[rel]["sha256_individual"] != h_atual:
            divergencias.append(f"[MODIFICADO] {rel}")
        elif cadeia_esperada[rel]["sha256_cascata"] != h_cascata:
            divergencias.append(f"[QUEBRA DE CASCATA] {rel}")

        hash_anterior = h_cascata

    atuais_rel = {str(p.relative_to(raiz)) for p in arquivos_atuais}
    for rel_antigo in cadeia_esperada:
        if rel_antigo not in atuais_rel:
            divergencias.append(f"[REMOVIDO] {rel_antigo}")

    print("=== [AUDITORIA DE INTEGRIDADE VORTEX V4.1] ===")
    print(f"Fonte do Manifesto   : {origem}")
    print(f"Hash Mestre Esperado : {manifesto['hash_mestre_final']}")
    print(f"Hash Mestre Atual    : {hash_anterior}")

    if not divergencias and hash_anterior == manifesto["hash_mestre_final"]:
        print("Status Final         : [ÍNTEGRO - 100% AUTENTICADO]")
    else:
        print(f"Status Final         : [ALERTA - {len(divergencias)} DIVERGÊNCIA(S)]")
        for d in divergencias:
            print(f"  -> {d}")

if __name__ == "__main__":
    auditar_integridade()
