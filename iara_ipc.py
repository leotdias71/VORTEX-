import sqlite3, json, os, datetime

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "db", "iara_core.db")
JSON_SYNC = os.path.join(BASE_DIR, "vortex_db.json")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL;")
    cur.execute("PRAGMA synchronous=NORMAL;")
    cur.execute("PRAGMA cache_size=-32000;")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ipc_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            nivel_origem INTEGER NOT NULL,
            agente_destino TEXT NOT NULL,
            vetor TEXT NOT NULL,
            payload TEXT NOT NULL,
            status TEXT DEFAULT 'PENDING'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            agente TEXT NOT NULL,
            severidade TEXT NOT NULL,
            alvo TEXT NOT NULL,
            detalhe TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def enqueue_task(nivel, agente, vetor, payload_dict):
    conn = init_db()
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO ipc_queue (timestamp, nivel_origem, agente_destino, vetor, payload) VALUES (?, ?, ?, ?, ?)",
        (ts, nivel, agente, vetor, json.dumps(payload_dict, ensure_ascii=False))
    )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db().close()
    enqueue_task(4, "ARA", "INIT_VORTEX_4_1", {"status": "OPERATIONAL", "db": DB_PATH})
    print(f"[IARA-IPC] Banco SQLite WAL inicializado em: {DB_PATH}")
