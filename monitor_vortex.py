#!/usr/bin/env python3
import os, sys, glob, time, json, subprocess
from datetime import datetime

LOG_FILE = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_monitor.log")
RAM_THRESHOLD_PERCENT = 85.0
CPU_THRESHOLD_PERCENT = 90.0
TEMP_THRESHOLD_CELSIUS = 70.0
SOCKET_THRESHOLD_TCP = 100
CHECK_INTERVAL_SECONDS = 10

def execute_cleanup():
    try:
        commands = [
            "apt-get clean -y 2>/dev/null",
            "pkg clean 2>/dev/null",
            "rm -rf $PREFIX/tmp/* 2>/dev/null",
            "rm -rf ~/.cache/* 2>/dev/null",
            "find $PREFIX/ -type f -name '*.pyc' -delete 2>/dev/null",
            "find $PREFIX/ -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null"
        ]
        for cmd in commands:
            subprocess.run(cmd, shell=True, check=False)
        return True
    except Exception:
        return False

def get_ram_usage():
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
        mem_data = {}
        for line in lines:
            parts = line.split(":")
            if len(parts) == 2:
                mem_data[parts[0].strip()] = int(parts[1].strip().split()[0])
        total = mem_data.get("MemTotal", 1)
        available = mem_data.get("MemAvailable", mem_data.get("MemFree", 0))
        used = total - available
        return round((used / total) * 100.0, 2), used // 1024, total // 1024
    except Exception:
        return 0.0, 0, 0

def get_cpu_usage():
    try:
        def read_stat():
            with open("/proc/stat", "r") as f:
                line = f.readline()
            fields = [float(x) for x in line.split()[1:]]
            return fields[3] + fields[4], sum(fields)
        idle1, total1 = read_stat()
        time.sleep(1)
        idle2, total2 = read_stat()
        idle_delta, total_delta = idle2 - idle1, total2 - total1
        return round((1.0 - (idle_delta / total_delta)) * 100.0, 2) if total_delta != 0 else 0.0
    except Exception:
        return 0.0

def get_soc_temperature():
    max_temp = 0.0
    try:
        for zone in glob.glob("/sys/class/thermal/thermal_zone*"):
            try:
                with open(os.path.join(zone, "temp"), "r") as f:
                    temp_val = int(f.readline().strip())
                    if temp_val > 1000:
                        temp_val = temp_val / 1000.0
                    if temp_val > max_temp and temp_val < 120.0:
                        max_temp = temp_val
            except Exception:
                continue
    except Exception:
        pass
    return round(max_temp, 1)

def get_active_sockets():
    sockets = {"tcp": 0, "udp": 0}
    for proto in ["tcp", "udp"]:
        path = f"/proc/net/{proto}"
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    sockets[proto] = len(f.readlines()[1:])
            except Exception:
                pass
    return sockets

def write_log(level, message, metrics):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": level,
        "message": message,
        "metrics": metrics
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

def run_daemon():
    write_log("INFO", "Daemon Vortex reativado com suporte térmico e monitorização de sockets de rede.", {})
    while True:
        cpu = get_cpu_usage()
        ram_pct, ram_used, ram_total = get_ram_usage()
        temp = get_soc_temperature()
        sockets = get_active_sockets()
        metrics = {
            "cpu_percent": cpu,
            "ram_percent": ram_pct,
            "ram_used_mb": ram_used,
            "ram_total_mb": ram_total,
            "soc_temp_celsius": temp,
            "sockets_tcp": sockets["tcp"],
            "sockets_udp": sockets["udp"]
        }
        alerts = []
        cleanup_executed = False
        if ram_pct >= RAM_THRESHOLD_PERCENT:
            cleanup_executed = execute_cleanup()
            alerts.append(f"RAM Excedida ({ram_pct}%) - Autolimpeza: {cleanup_executed}")
        if cpu >= CPU_THRESHOLD_PERCENT:
            alerts.append(f"CPU Elevada ({cpu}%)")
        if temp >= TEMP_THRESHOLD_CELSIUS:
            alerts.append(f"Superaquecimento do SoC ({temp}°C)")
        if sockets["tcp"] >= SOCKET_THRESHOLD_TCP:
            alerts.append(f"Sobrecarga de Sockets TCP ({sockets['tcp']} conexões)")
            
        if alerts:
            write_log("WARNING", " | ".join(alerts), metrics)
        else:
            write_log("INFO", "Status nominal do sistema", metrics)
            
        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    run_daemon()
