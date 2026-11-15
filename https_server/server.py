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
