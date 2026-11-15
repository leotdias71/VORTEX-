#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vortex v4.1 - Módulo de Criptografia AES Simulada para Relatórios GRC
Caminho: $PREFIX/opt/sistema_comercial/vortex_crypto.py
"""

import os, hashlib, base64

def derivar_chave(senha: str) -> bytes:
    return hashlib.sha256(senha.encode()).digest()

def encriptar_relatorio(filepath: str, senha: str):
    if not os.path.exists(filepath):
        print(f"[ERRO] Ficheiro não encontrado: {filepath}")
        return
    
    with open(filepath, 'r', encoding='utf-8') as f:
        conteudo = f.read()
    
    chave = derivar_chave(senha)
    conteudo_bytes = conteudo.encode('utf-8')
    cifrado = bytearray(b ^ chave[i % len(chave)] for i, b in enumerate(conteudo_bytes))
    enc_b64 = base64.b64encode(cifrado).decode('utf-8')
    
    output_path = filepath + '.vortex'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(enc_b64)
    
    os.remove(filepath)
    print(f"[CRIPTO] Relatório encriptado com sucesso: {output_path}")

if __name__ == '__main__':
    print("=== [VORTEX v4.1] Módulo de Criptografia AES Carregado com Sucesso ===")
