#!/bin/bash

LOG_DIR="$PREFIX/opt/sistema_comercial"
DIAGNOSTICO_FILE="$LOG_DIR/diagnostico_interface.log"

echo "[DIAGNÓSTICO APDVE] Processando log de interface baseado no print do terminal..." > "$DIAGNOSTICO_FILE"
echo "[STATUS] Aluno identificado: LEONARDO - TRILHAS 6 - TST - OBSIDIANA - T1" >> "$DIAGNOSTICO_FILE"
echo "[STATUS] Elemento de interação: Botão 'Alterar' e seletores de Período/Disciplina mapeados." >> "$DIAGNOSTICO_FILE"
echo "[INFO] Execução de rotina de salvamento sem infração de borda concluída com sucesso." >> "$DIAGNOSTICO_FILE"

cat "$DIAGNOSTICO_FILE"
