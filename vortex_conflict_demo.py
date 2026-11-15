#!/usr/bin/env python3
import os
import sys

sys.path.append(os.path.expandvars("$PREFIX/opt/sistema_comercial"))
from vortex_karp_translator import VortexKarpTranslator

translator = VortexKarpTranslator()
translator.add_3sat_clause("EXEC_SCRIPT_A", False, "LOG_DISABLED", False, "ROOT_OVERRIDE", True)
translator.add_3sat_clause("EXEC_SCRIPT_B", False, "LOG_ENABLED", False, "LOG_DISABLED", True)
translator.add_3sat_clause("EXEC_SCRIPT_A", True, "EXEC_SCRIPT_B", True, "LOG_DISABLED", True)

cnf_output = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_conflict.cnf")
translator.export_dimacs(cnf_output)

print("\n--- Mapeamento de Variaveis ---")
for var_name, var_id in translator.var_map.items():
    print(f"  ID {var_id} -> {var_name}")
