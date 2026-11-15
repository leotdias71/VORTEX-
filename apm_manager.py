#!/usr/bin/env python3
import sys, subprocess, os

def execute_privileged_task(command):
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("[✓] APM OK:\n", result.stdout)
    except subprocess.CalledProcessError as e:
        print("[!] APM Erro:\n", e.stderr)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        execute_privileged_task(" ".join(sys.argv[1:]))
