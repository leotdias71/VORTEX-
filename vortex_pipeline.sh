#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
PYTHON_TRANSLATOR="$BASE_DIR/vortex_conflict_demo.py"
CNF_FILE="$BASE_DIR/vortex_conflict.cnf"
SOLVER_SRC="$BASE_DIR/vortex_dimacs_solver.cpp"
SOLVER_BIN="$BASE_DIR/vortex_dimacs_solver"

echo "=== [VORTEX v4.1 - PIPELINE DE ORQUESTRAÇÃO #SAT] ==="

if [ -f "$PYTHON_TRANSLATOR" ]; then
    echo "[+] A gerar grafo de restricoes (Python)..."
    python3 "$PYTHON_TRANSLATOR"
else
    echo "[✘] Erro: Ficheiro $PYTHON_TRANSLATOR nao encontrado."
    exit 1
fi

if [ ! -f "$SOLVER_BIN" ]; then
    echo "[+] Binario do solver nao encontrado. A compilar via Clang++ (-O3)..."
    if [ -f "$SOLVER_SRC" ]; then
        clang++ -O3 -std=c++20 "$SOLVER_SRC" -o "$SOLVER_BIN"
        echo "[✔] Compilacao concluida."
    else
        echo "[✘] Erro: Ficheiro fonte $SOLVER_SRC nao encontrado."
        exit 1
    fi
fi

if [ -f "$CNF_FILE" ]; then
    echo -e "\n[+] A executar auditoria formal #SAT..."
    "$SOLVER_BIN" "$CNF_FILE"
else
    echo "[✘] Erro: Ficheiro $CNF_FILE nao encontrado."
    exit 1
fi

echo -e "\n[✔] Pipeline concluido com sucesso."
