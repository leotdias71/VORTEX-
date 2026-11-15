import os
import ast
import json

base_path = os.path.expandenv("$PREFIX/opt/sistema_comercial")
os.makedirs(base_path, exist_ok=True)

class SecurityAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues = []

    def visit_Call(self, node):
        # Verifica chamadas diretas de funções perigosas
        if isinstance(node.func, ast.Name):
            if node.func.id in ['eval', 'exec']:
                self.issues.append(f"ALERTA CRÍTICO: Uso de '{node.func.id}' detectado.")
        # Verifica chamadas de módulos como os.system ou subprocess.Popen
        elif isinstance(node.func, ast.Attribute):
            if node.func.attr in ['system', 'popen', 'call']:
                self.issues.append(f"AVISO DE SEGURANÇA: Execução de comando via '{node.func.attr}'.")
        self.generic_visit(node)

def analyze_script(file_path):
    if not os.path.exists(file_path):
        return {"error": "Arquivo não encontrado"}
    
    with open(file_path, "r") as f:
        tree = ast.parse(f.read(), filename=file_path)
    
    analyzer = SecurityAnalyzer()
    analyzer.visit(tree)
    return {"file": file_path, "issues_found": analyzer.issues}

if __name__ == "__main__":
    target_script = os.path.join(base_path, "vortex_recon.py")
    results = analyze_script(target_script)
    
    out_file = os.path.join(base_path, "analyzer_results.json")
    with open(out_file, "w") as f:
        json.dump(results, f, indent=4)
        
    print(f"[V-ANALYZER] Análise concluída no arquivo: {target_script}")
    print(f"[V-ANALYZER] Relatório salvo em: {out_file}")
