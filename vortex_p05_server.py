#!/data/data/com.termux/files/usr/bin/python3
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from iara_cli_bridge import sync_state

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "vortex_db.json")
HOST = "127.0.0.1"
PORT = 8080

HTML_DASHBOARD = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>VORTEX v4.1 :: Painel P05</title>
<style>
  body { background:#0b0f14; color:#e6edf3; font-family:monospace; margin:0; padding:16px; }
  h1 { color:#3fb950; font-size:1.2rem; border-bottom:1px solid #30363d; padding-bottom:8px; }
  .card { background:#161b22; border:1px solid #30363d; border-radius:6px; padding:12px; margin-bottom:12px; }
  .label { color:#8b949e; font-size:0.85rem; }
  .val { color:#58a6ff; font-weight:bold; }
  .ok { color:#3fb950; font-weight:bold; }
  pre { white-space:pre-wrap; word-wrap:break-word; font-size:0.8rem; color:#c9d1d9; }
  button { background:#238636; color:#fff; border:none; padding:10px 14px; border-radius:5px; font-family:monospace; width:100%; font-size:0.95rem; }
</style>
</head>
<body>
  <h1>[VORTEX v4.1] TELEMETRIA & AUDITORIA P05</h1>
  <div class="card" id="hw-box">A carregar telemetria...</div>
  <div class="card">
    <div class="label">HISTORICO RECENTE (vortex_db.json)</div>
    <pre id="events-box">Aguardando dados...</pre>
  </div>
  <button onclick="carregarDados()">ATUALIZAR ESTADO AGORA</button>
<script>
async function carregarDados() {
  try {
    const res = await fetch('/api/state');
    const data = await res.json();
    const hw = (data.ultima_telemetria && data.ultima_telemetria.hardware) || {};
    document.getElementById('hw-box').innerHTML =
      '<div><span class="label">SISTEMA:</span> <span class="ok">' + (data.sistema || 'Vortex v4.1') + ' (Agente ' + (data.agente_local || 'IARA') + ')</span></div>' +
      '<div><span class="label">DISPOSITIVO:</span> <span class="val">' + (hw.modelo || 'N/D') + ' (Android ' + (hw.android || 'N/D') + ')</span></div>' +
      '<div><span class="label">RAM LIVRE:</span> <span class="val">' + (hw.ram_livre || 'N/D') + '</span> | <span class="label">DISCO:</span> <span class="val">' + (hw.armazenamento_livre || 'N/D') + '</span></div>' +
      '<div><span class="label">EVENTOS REGISTADOS:</span> <span class="ok">' + (data.historico_eventos ? data.historico_eventos.length : 0) + '</span></div>';
    const ultimos = (data.historico_eventos || []).slice(-5).reverse();
    document.getElementById('events-box').textContent = JSON.stringify(ultimos, null, 2);
  } catch (e) {
    document.getElementById('hw-box').textContent = 'Erro ao ler API local: ' + e;
  }
}
carregarDados();
setInterval(carregarDados, 5000);
</script>
</body>
</html>
"""

class VortexHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/state":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            if os.path.exists(DB_PATH):
                with open(DB_PATH, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.wfile.write(b'{"erro": "vortex_db.json nao encontrado"}')
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_DASHBOARD.encode("utf-8"))

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    sync_state("P05_WEBSERVER_START", {"host": HOST, "porta": PORT, "url": f"http://{HOST}:{PORT}"})
    server = HTTPServer((HOST, PORT), VortexHandler)
    print(f"[OK] Servidor P05 ativo em http://{HOST}:{PORT}")
    server.serve_forever()
