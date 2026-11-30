import os, json, sqlite3, datetime

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "db", "iara_core.db")
BRIDGE_DIR = os.path.join(BASE_DIR, "bridge")

def export_for_colab():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT vetor, timestamp FROM state_registry ORDER BY timestamp DESC LIMIT 10")
    estados = [{"vetor": r[0], "timestamp": r[1]} for r in cur.fetchall()]

    cur.execute("SELECT alvo, tipo, dado FROM osint_intel ORDER BY id DESC LIMIT 50")
    osint_data = [{"alvo": r[0], "tipo": r[1], "dado": r[2]} for r in cur.fetchall()]

    conn.close()

    pacote = {
        "origem": "Termux_Xiaomi_Redmi_A3x",
        "destino": "Google_Colab_Nivel_2_AEO",
        "exportado_em_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "estados_ativos": estados,
        "dados_osint_para_correlacao": osint_data
    }

    out_file = os.path.join(BRIDGE_DIR, "colab_payload.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(pacote, f, ensure_ascii=False, indent=2)

    print(f"[COLAB-BRIDGE] Pacote de offloading gerado com sucesso em: {out_file}")
    print(f"[COLAB-BRIDGE] Registros empacotados -> Estados: {len(estados)} | Dados OSINT: {len(osint_data)}")

if __name__ == "__main__":
    export_for_colab()
