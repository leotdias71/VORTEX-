#!/bin/bash

BASE_DIR="$PREFIX/opt/sistema_comercial"

while true; do
    clear
    echo "=================================================="
    echo "       SISTEMA VORTEX v4.1 - PAINEL LOCAL        "
    echo "=================================================="
    echo " 1) Gerar Novo Nó de Estado Semântico (SSN)"
    echo " 2) Listar e Auditar Nós SSN Salvos"
    echo " 3) Executar Daemon de Varredura Contínua"
    echo " 4) Sair"
    echo "=================================================="
    read -p "Selecione uma opção [1-4]: " opcao

    case $opcao in
        1)
            echo -e "\n[EXECUTANDO]: vortex_ssn_core.py..."
            python3 $BASE_DIR/vortex_ssn_core.py
            read -p "Pressione ENTER para voltar ao menu..."
            ;;
        2)
            echo -e "\n[EXECUTANDO]: vortex_read_nodes.py..."
            python3 $BASE_DIR/vortex_read_nodes.py
            read -p "Pressione ENTER para voltar ao menu..."
            ;;
        3)
            echo -e "\n[EXECUTANDO]: ssn_daemon.sh..."
            bash $BASE_DIR/ssn_daemon.sh
            read -p "Pressione ENTER para voltar ao menu..."
            ;;
        4)
            echo -e "\nSaindo do Painel Vortex."
            exit 0
            ;;
        *)
            echo -e "\n[ERRO] Opção inválida!"
            sleep 1
            ;;
    esac
done
