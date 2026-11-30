#!/data/data/com.termux/files/usr/bin/python3
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")

def read_first_line(path, default="indisponivel"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.readline().strip()
    except Exception:
        return default

def get_mem_available():
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return "indisponivel"

def count_proc_net(proto):
    path = f"/proc/net/{proto}"
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            return max(0, len(lines) - 1)
    except Exception:
        return -1

def check_rish():
    if not shutil.which("rish"):
        return False
    try:
        res = subprocess.run(["rish", "-c", "id"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        return res.returncode == 0
    except Exception:
        return False

def tail_file(path, max_lines=5):
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return [line.rstrip("\n") for line in f.readlines()[-max_lines:]]
    except Exception:
        return []

def main():
    os.makedirs(BASE_DIR, exist_ok=True)
    total, used, free = shutil.disk_usage(BASE_DIR)
    rish_ativo = check_rish()

    estado = {
        "sistema": "Vortex",
        "versao": "4.1",
        "repositorio_alvo": "leotdias71/VORTEX-",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "arquitetura_mobile": {
            "nivel_4_raiz": "GEMINI",
            "nivel_3_seguranca_diagnostico": "TERMUX (AC/APDVE/AOSTJ) + PCAPdroid",
            "nivel_2_processamento_pesado": "GOOGLE_COLAB (AEO)",
            "nivel_1_varredura_local": "TERMUX (ARA)"
        },
        "telemetria_local": {
            "load_avg": read_first_line("/proc/loadavg"),
            "ram_disponivel": get_mem_available(),
            "armazenamento_livre_mb": round(free / (1024 * 1024), 2),
            "sockets_tcp": count_proc_net("tcp") + max(0, count_proc_net("tcp6")),
            "sockets_udp": count_proc_net("udp") + max(0, count_proc_net("udp6")),
            "ponte_rish_shizuku": rish_ativo
        },
        "modulos_registrados": {
            "protocolo_vortex_termux": os.path.isfile(os.path.join(BASE_DIR, "protocolo_vortex_termux.sh")),
            "vortex_shizuku_bridge": os.path.isfile(os.path.join(BASE_DIR, "vortex_shizuku_bridge.sh")),
            "auditoria_nativa_vortex": os.path.isfile(os.path.join(BASE_DIR, "auditoria_nativa_vortex.sh")),
            "monitor_vortex": os.path.isfile(os.path.join(BASE_DIR, "monitor_vortex.sh")),
            "acelera_youtube_vortex": os.path.isfile(os.path.join(BASE_DIR, "acelera_youtube_vortex.sh"))
        },
        "ultimos_logs": {
            "monitor_continuo": tail_file(os.path.join(BASE_DIR, "monitor_continuo.log"), 3),
            "youtube_aceleracao": tail_file(os.path.join(BASE_DIR, "youtube_aceleracao.log"), 3)
        }
    }

    tmp_file = DB_FILE + ".tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=2, ensure_ascii=False)
    os.replace(tmp_file, DB_FILE)

    print("=== [VORTEX_ORQUESTRADOR_PYTHON_OK] ===")
    print(json.dumps(estado, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
