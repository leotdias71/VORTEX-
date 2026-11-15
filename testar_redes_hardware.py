#!/usr/bin/env python3
import os, sys, glob, time, json

def get_soc_temperature():
    temps = {}
    try:
        thermal_zones = glob.glob("/sys/class/thermal/thermal_zone*")
        for zone in thermal_zones:
            try:
                with open(os.path.join(zone, "type"), "r") as f:
                    zone_type = f.readline().strip()
                with open(os.path.join(zone, "temp"), "r") as f:
                    temp_val = int(f.readline().strip())
                    if temp_val > 1000:
                        temp_val = temp_val / 1000.0
                    temps[zone_type] = round(temp_val, 1)
            except Exception:
                continue
    except Exception:
        pass
    return temps

def get_active_sockets():
    sockets_summary = {"tcp": 0, "udp": 0}
    for proto in ["tcp", "udp"]:
        path = f"/proc/net/{proto}"
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    lines = f.readlines()[1:]
                    sockets_summary[proto] = len(lines)
            except Exception:
                pass
    return sockets_summary

def run_diagnostics():
    print("====================================================")
    print("    VORTEX v4.1 - DIAGNÓSTICO DE REDE E HARDWARE    ")
    print("====================================================")
    
    temps = get_soc_temperature()
    print("\n[1/2] SENSORES TÉRMICOS DO SoC (System on a Chip):")
    if temps:
        count = 0
        for name, temp in temps.items():
            if count < 8:
                print(f"  • {name}: {temp}°C")
                count += 1
    else:
        print("  • Sensores térmicos indisponíveis ou sem permissão direta.")

    sock_info = get_active_sockets()
    print("\n[2/2] MÉTRICAS DE SOCKETS DE REDE:")
    print(f"  • Total de Sockets TCP (Transmission Control Protocol): {sock_info['tcp']}")
    print(f"  • Total de Sockets UDP (User Datagram Protocol): {sock_info['udp']}")
    print("====================================================")

if __name__ == "__main__":
    run_diagnostics()
