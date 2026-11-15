#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
WORKDIR="$PREFIX/opt/sistema_comercial/https_server"
mkdir -p "$WORKDIR" && cd "$WORKDIR"
pkill -f "python3 server.py"
pkill -f "cloudflared"

cat << 'SERVEREOF' > server.py
import http.server, socketserver, ssl, threading, os
DIRECTORY = os.path.expandvars("$PREFIX/opt/sistema_comercial/https_server")
class VortexHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
def start_http():
    httpd = socketserver.TCPServer(('0.0.0.0', 8080), VortexHandler)
    httpd.serve_forever()
def start_https():
    httpd = socketserver.TCPServer(('0.0.0.0', 8443), VortexHandler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile="cert.pem", keyfile="key.pem")
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()
if __name__ == "__main__":
    os.chdir(DIRECTORY)
    threading.Thread(target=start_http, daemon=True).start()
    threading.Thread(target=start_https, daemon=True).start()
    threading.Event().wait()
SERVEREOF

nohup python3 server.py > server.log 2>&1 &
sleep 2
nohup cloudflared tunnel --url http://127.0.0.1:8080 > tunnel.log 2>&1 &
sleep 6
echo "--- URLs DE ACESSO ---"
echo "Local (no Chrome do telemóvel): http://127.0.0.1:8080"
echo "Público HTTPS:"
grep -o "https://[a-zA-Z0-9-]*\.trycloudflare\.com" tunnel.log | tail -n 1
