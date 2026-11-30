import os, re, sys, json, sqlite3, datetime

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "db", "iara_core.db")

def init_scope_table():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bounty_scopes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            programa TEXT NOT NULL,
            dominio_autorizado TEXT NOT NULL UNIQUE,
            exclusoes_regex TEXT DEFAULT '',
            status TEXT DEFAULT 'ATIVO',
            criado_em TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def register_scope(programa, dominio, exclusoes=""):
    conn = init_scope_table()
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    dominio_limpo = dominio.strip().lower()
    conn.execute("""
        INSERT INTO bounty_scopes (programa, dominio_autorizado, exclusoes_regex, criado_em)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(dominio_autorizado) DO UPDATE SET
            programa=excluded.programa,
            exclusoes_regex=excluded.exclusoes_regex,
            status='ATIVO'
    """, (programa, dominio_limpo, exclusoes, ts))
    conn.commit()
    conn.close()
    print(f"[TRIAGE-ESCOPO] Programa '{programa}' | Alvo '{dominio_limpo}' registrado e validado.")

def is_target_authorized(alvo):
    alvo_limpo = alvo.strip().lower()
    conn = init_scope_table()
    cur = conn.cursor()
    cur.execute("SELECT programa, dominio_autorizado, exclusoes_regex FROM bounty_scopes WHERE status = 'ATIVO'")
    regras = cur.fetchall()
    conn.close()

    for programa, dom, excl in regras:
        dom_base = dom.lstrip("*.")
        if alvo_limpo == dom_base or alvo_limpo.endswith("." + dom_base):
            if excl:
                for padrao in [p.strip() for p in excl.split(",") if p.strip()]:
                    if re.search(padrao, alvo_limpo):
                        print(f"[BLOQUEIO-LEGAL] Alvo '{alvo_limpo}' esta OUT-OF-SCOPE (proibido pela regra '{padrao}').")
                        return False
            print(f"[AUTORIZADO-IN-SCOPE] Alvo '{alvo_limpo}' aprovado no programa '{programa}'.")
            return True

    print(f"[BLOQUEIO-LEGAL] Alvo '{alvo_limpo}' nao consta em nenhum escopo autorizado cadastrado.")
    return False

if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "ADD":
        excl_arg = sys.argv[4] if len(sys.argv) > 4 else ""
        register_scope(sys.argv[2], sys.argv[3], excl_arg)
    elif len(sys.argv) >= 3 and sys.argv[1] == "CHECK":
        sys.exit(0 if is_target_authorized(sys.argv[2]) else 1)
    else:
        register_scope("Programa_Demonstracao_IANA", "example.com", "admin.example.com,pagamentos.example.com")
        is_target_authorized("example.com")
