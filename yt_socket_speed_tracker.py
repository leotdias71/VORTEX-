import subprocess
import time
import sys

def get_active_tcp_sockets():
    try:
        res = subprocess.run(["ss", "-tna", "state", "established"], capture_output=True, text=True)
        lines = res.stdout.strip().split("\n")
        return len(lines) - 1 if len(lines) > 1 else 0
    except Exception:
        return 0

def run_tracked_download(url):
    print(f"[*] Iniciando análise de sockets e download de: {url}")
    cmd = ["yt-dlp", "--newline", "-o", "$PREFIX/opt/sistema_comercial/test_tracked.%(ext)s", url]
    
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    while True:
        line = proc.stdout.readline()
        if not line and proc.poll() is not None:
            break
        if line:
            line_str = line.strip()
            if "[download]" in line_str and "%" in line_str:
                active_sockets = get_active_tcp_sockets()
                print(f"{line_str} | [Sockets TCP Ativos: {active_sockets}]")
            else:
                print(line_str)
        time.sleep(0.1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python yt_socket_speed_tracker.py <URL>")
        sys.exit(1)
    run_tracked_download(sys.argv[1])
