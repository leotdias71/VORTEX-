#!/usr/bin/env bash
# SecVault - Módulo de Cifragem e Leitura Segura de Credenciais

VAULT_DIR="$PREFIX/opt/sistema_comercial"
VAULT_FILE="$VAULT_DIR/senhas.txt.gpg"
PLAIN_FILE="$VAULT_DIR/senhas.txt"

check_deps() {
    if ! command -v gpg &> /dev/null; then
        pkg install gnupg -y
    fi
}

encrypt_credentials() {
    check_deps
    if [ -f "$PLAIN_FILE" ]; then
        gpg --symmetric --cipher-algo AES256 -o "$VAULT_FILE" "$PLAIN_FILE"
        shred -u "$PLAIN_FILE"
        chmod 600 "$VAULT_FILE"
        echo "[+] Cifragem concluída. Arquivo original removido com destruição segura."
    else
        echo "[-] Erro: $PLAIN_FILE não localizado."
    fi
}

read_credentials() {
    check_deps
    if [ -f "$VAULT_FILE" ]; then
        gpg --decrypt --quiet "$VAULT_FILE"
    else
        echo "[-] Erro: Cofre $VAULT_FILE não localizado."
    fi
}

case "$1" in
    --encrypt|-e)
        encrypt_credentials
        ;;
    --read|-r)
        read_credentials
        ;;
    *)
        echo "Uso: $0 {--encrypt|-e | --read|-r}"
        ;;
esac
