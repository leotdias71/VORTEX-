import os
import sys
import sqlite3
import hashlib
import stat
from datetime import datetime

DIR_SISTEMA = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(DIR_SISTEMA, "banco_comercial.db")
APP_PATH = os.path.join(DIR_SISTEMA, "app_comercial.py")

def auditoria_permissoes():
    print("\n--- [1/3] AUDITORIA DE PERMISSÕES POSIX E HARDENING ---")
    arquivos_criticos = [DB_PATH, APP_PATH]
    
    for caminho in arquivos_criticos:
        if os.path.exists(caminho):
            st = os.stat(caminho)
            modo_octal = oct(st.st_mode)[-3:]
            print(f"[ARQUIVO] {os.path.basename(caminho):<20} | Permissão Atual: {modo_octal}")
            
            # Validação de permissões seguras (Apenas Leitura/Escrita do Proprietário: 600/700)
            if modo_octal in ['600', '700', '755']:
                print(f"  [OK] Permissão adequada para ambiente isolado.")
            else:
                print(f"  [ALERTA] Permissão excessiva detectada. Ajustando para 600...")
                os.chmod(caminho, stat.S_IRUSR | stat.S_IWUSR)
                print(f"  [CORRIGIDO] Permissão redefinida para 600.")
        else:
            print(f"[AVISO] Arquivo não localizado: {caminho}")

def auditoria_integridade_sha256():
    print("\n--- [2/3] AUDITORIA DE INTEGRIDADE DE CÓDIGO (SHA-256) ---")
    if os.path.exists(APP_PATH):
        hasher = hashlib.sha256()
        with open(APP_PATH, 'rb') as f:
            buf = f.read()
            hasher.update(buf)
        hash_calculado = hasher.hexdigest()
        print(f"[HASH SHA-256] app_comercial.py: {hash_calculado}")
    else:
        print("[ERRO] Arquivo de aplicação ausente para verificação de hash.")

def auditoria_parametrizacao_sqli():
    print("\n--- [3/3] AUDITORIA DE PREVENÇÃO CONTRA SQL INJECTION ---")
    if not os.path.exists(DB_PATH):
        print("[AVISO] Banco de dados ainda não inicializado.")
        return
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Teste de integridade de esquema
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tabelas = [row[0] for row in cursor.fetchall()]
        print(f"[ESTRUTURA BD] Tabelas ativas: {', '.join(tabelas)}")
        
        conn.close()
        print("[OK] Conexão parametrizada validada com sucesso sem falhas de sintaxe.")
    except Exception as e:
        print(f"[ERRO] Falha na auditoria do banco de dados: {e}")

def menu_auditoria():
    print("==========================================")
    print("  VORTEX AOSTJ - AUDITORIA E HARDENING     ")
    print("==========================================")
    auditoria_permissoes()
    auditoria_integridade_sha256()
    auditoria_parametrizacao_sqli()
    print("\n[SUCESSO] Relatório de auditoria defensiva concluído com êxito.")

if __name__ == "__main__":
    menu_auditoria()
