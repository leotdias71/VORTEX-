import os
import re
import hashlib

# Dicionário de hashes SHA-1 de senhas críticas/padrão
KNOWN_WEAK_HASHES = {
    "4b930ae2776e7568e1d40bff8d2f3e4fefc591c6": "admin",
    "7c4a8d09ca3762af61e59520943dc26494f8941b": "123456",
    "5baa61e4c9b93f3f0682250b6cf8331b7ee68fd8": "password",
    "d033e22ae348aeb5660fc2140aec35850c4da997": "admin123"
}

# Expressões regulares para identificar credenciais em código
PATTERNS = [
    (re.compile(r'(?i)(password|passwd|pwd|secret|token|api_key)\s*=\s*["\']([^"\']+)["\']'), "Credencial em texto claro"),
    (re.compile(r'\b[a-fA-F0-9]{40}\b'), "Possível Hash SHA-1 detectado"),
    (re.compile(r'\b[a-fA-F0-9]{32}\b'), "Possível Hash MD5 detectado")
]

def audit_directory(path):
    print(f"[*] Iniciando varredura em: {path}\n" + "="*50)
    vulnerabilities = 0

    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith(('.py', '.json', '.env', '.yml', '.yaml', '.sh')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        for line_num, line in enumerate(f, 1):
                            line_clean = line.strip()
                            
                            # Validação contra dicionário de hashes conhecidos
                            for weak_hash, plain in KNOWN_WEAK_HASHES.items():
                                if weak_hash in line_clean.lower():
                                    print(f"[CRÍTICO] Hash de senha fraca '{plain}' detectado!")
                                    print(f"  -> Arquivo: {filepath}:{line_num}")
                                    vulnerabilities += 1

                            # Validação via Regex
                            for pattern, desc in PATTERNS:
                                matches = pattern.findall(line_clean)
                                if matches:
                                    # Evita falsos positivos em linhas de comentários/imports
                                    if not line_clean.startswith('#') and not 'import' in line_clean:
                                        print(f"[ALERTA] {desc}")
                                        print(f"  -> Arquivo: {filepath}:{line_num}")
                                        print(f"  -> Linha: {line_clean[:80]}")
                                        vulnerabilities += 1
                except Exception as e:
                    pass

    print("="*50)
    print(f"[*] Varredura concluída. Total de alertas/vulnerabilidades: {vulnerabilities}")

if __name__ == "__main__":
    target = os.path.expandparams("$PREFIX/opt/sistema_comercial/")
    audit_directory(target)
