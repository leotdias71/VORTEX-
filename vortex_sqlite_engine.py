import sqlite3
import os
import time

class VortexOfflineDB:
    def __init__(self, db_name: str = "vortex_local.db"):
        self.prefix = os.environ.get("PREFIX", "")
        self.db_path = os.path.join(self.prefix, "opt/sistema_comercial", db_name)
        self.init_db()

    def init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS arvore_semantica (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                origem TEXT,
                estado TEXT,
                hash_status TEXT
            )
        """)
        conn.commit()
        conn.close()

    def insert_record(self, origem: str, estado: str, hash_status: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO arvore_semantica (timestamp, origem, estado, hash_status)
            VALUES (?, ?, ?, ?)
        """, (time.time(), origem, estado, hash_status))
        conn.commit()
        conn.close()

if __name__ == "__main__":
    db = VortexOfflineDB()
    db.insert_record("Termux_RedmiA3x", "OPERACIONAL", "SHA256_VALIDATED")
    print("Banco de dados SQLite offline inicializado e registro salvo.")
