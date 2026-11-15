#!/usr/bin/env python3
import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

PORT = 8080
STATES_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial/states")

class VortexBridgeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            files = os.listdir(STATES_DIR) if os.path.exists(STATES_DIR) else []
            response = {
                "status": "ACTIVE",
                "node_environment": "TERMUX",
                "total_ssn_nodes": len(files),
                "nodes": files
            }
            self.wfile.write(json.dumps(response).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/sync_ssn":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                node_id = payload.get("ssn_header", {}).get("node_id", "external_sync")
                file_path = os.path.join(STATES_DIR, f"ssn_remote_{node_id[:8]}.json")
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2, ensure_ascii=False)
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "SUCCESS", "saved_as": file_path}).encode("utf-8"))
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ERROR", "message": str(e)}).encode("utf-8"))

if __name__ == "__main__":
    os.makedirs(STATES_DIR, exist_ok=True)
    server = HTTPServer(("0.0.0.0", PORT), VortexBridgeHandler)
    print(f"[VORTEX BRIDGE] Servidor ativo em 0.0.0.0:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[VORTEX BRIDGE] Servidor encerrado.")
