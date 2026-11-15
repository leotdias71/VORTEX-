from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Sistema Vortex - Dashboard</title>
    <style>
        body { background-color: #0f172a; color: #f8fafc; font-family: monospace; padding: 40px; }
        .container { max-width: 800px; margin: auto; border: 1px solid #334155; padding: 20px; border-radius: 8px; }
        h1 { color: #38bdf8; }
        .status { color: #4ade80; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Ecossistema Vortex - Nível 4</h1>
        <p>Status do Servidor: <span class="status">OPERACIONAL [ADFP ATIVO]</span></p>
        <p>Ambiente: Termux (Rota oficial: $PREFIX/opt/sistema_comercial/)</p>
        <p>Árvore Semântica e Agentes Integrados: Sincronizados.</p>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
