#!/usr/bin/env python3
import os, json
from http.server import HTTPServer, BaseHTTPRequestHandler

HOST, PORT = "127.0.0.1", 8888
TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = json.loads(self.rfile.read(length).decode('utf-8'))
        filename, content = data.get("filename"), data.get("content")
        if filename and content is not None:
            path = os.path.join(TARGET_DIR, os.path.basename(filename))
            with open(path, "w", encoding="utf-8") as f: f.write(content)
            if filename.endswith((".sh", ".py")): os.chmod(path, 0o755)
            self._send(200, {"status": "success", "path": path})
        else:
            self._send(400, {"status": "error"})
    def _send(self, code, res):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(res).encode('utf-8'))
    def log_message(self, *args): return

if __name__ == "__main__":
    HTTPServer((HOST, PORT), Handler).serve_forever()
