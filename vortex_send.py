#!/usr/bin/env python3
import sys
import os
import json
import urllib.request

def send_payload(filename: str, content: str):
    url = "http://127.0.0.1:8888"
    payload = {"filename": filename, "content": content}
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"[✔] Sucesso: {result.get('path')}")
    except Exception as e:
        print(f"[✘] Erro ao enviar payload: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python3 vortex_send.py <nome_do_ficheiro> <conteudo>")
        sys.exit(1)

    send_payload(sys.argv[1], sys.argv[2])
