#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_karp_translator.py
# Tradutor de regras para formato DIMACS CNF (Vortex v4.1)

import sys
import os

class VortexKarpTranslator:
    def __init__(self):
        self.var_map = {}
        self.rev_var_map = {}
        self.clauses = []
        self.next_var_id = 1

    def get_var_id(self, var_name: str) -> int:
        if var_name not in self.var_map:
            self.var_map[var_name] = self.next_var_id
            self.rev_var_map[self.next_var_id] = var_name
            self.next_var_id += 1
        return self.var_map[var_name]

    def add_3sat_clause(self, lit1: str, neg1: bool, lit2: str, neg2: bool, lit3: str, neg3: bool):
        id1 = -self.get_var_id(lit1) if neg1 else self.get_var_id(lit1)
        id2 = -self.get_var_id(lit2) if neg2 else self.get_var_id(lit2)
        id3 = -self.get_var_id(lit3) if neg3 else self.get_var_id(lit3)
        self.clauses.append((id1, id2, id3))

    def export_dimacs(self, output_path: str):
        num_vars = len(self.var_map)
        num_clauses = len(self.clauses)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("c DIMACS CNF gerado pelo Vortex v4.1 (Translator Karp)\n")
            for var_name, var_id in self.var_map.items():
                f.write(f"c Mapeamento: Variable {var_id} -> {var_name}\n")
            f.write(f"p cnf {num_vars} {num_clauses}\n")
            for c in self.clauses:
                f.write(f"{c[0]} {c[1]} {c[2]} 0\n")

        print(f"[✔] Ficheiro DIMACS exportado com sucesso: {output_path}")

if __name__ == "__main__":
    translator = VortexKarpTranslator()
    
    # Exemplo de tradução de regras de acesso do sistema
    translator.add_3sat_clause("AC_GRANTED", False, "AOSTJ_VALID", True, "APDVE_LOG_OK", False)
    translator.add_3sat_clause("AOSTJ_VALID", False, "TERMUX_EXEC", False, "ROOT_OVERRIDE", True)

    out_file = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_rules.cnf")
    translator.export_dimacs(out_file)
