#!/data/data/com.termux/files/usr/bin/bash
DIR_DESTINO="$PREFIX/opt/sistema_comercial"
mkdir -p "$DIR_DESTINO"

if ! command -v gp &> /dev/null; then
    echo "[!] Erro: PARI/GP não instalado. Execute: pkg install pari"
    exit 1
fi

gp -q << 'PARI_EOF'
default(timer, 1);
print("--- TESTE DE ARITMÉTICA CRIPTOGRÁFICA ---");
p = nextprime(2^256 + random(1000000));
q = nextprime(2^256 + random(1000000));
n = p * q;
phi = (p - 1) * (q - 1);
e = 65537;
d = Lift(Mod(e, phi)^-1);
print("Módulo N (bits): ", bitlength(n));
print("Validação e*d mod phi == 1: ", (e * d) % phi == 1);
quit;
PARI_EOF
