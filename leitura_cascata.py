#!/usr/bin/env python3
import os
import sys
import time
import glob
import shutil
import subprocess
from datetime import datetime

OPERADOR = "Leonardo Teodoro Dias"
DIRETORIO_BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")

def tocar_tom(duracao, frequencia, rotulo):
    print(f"[{rotulo}] {frequencia}Hz ({duracao}s)")
    if shutil.which("play") is not None:
        subprocess.run(
            ["play", "-q", "-n", "synth", str(duracao), "sin", str(frequencia)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    else:
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(duracao)

def sequencia_abertura():
    tocar_tom(0.8, 800, "BIP LONGO INICIAL")
    time.sleep(0.25)
    for i in range(1, 4):
        tocar_tom(0.25, 1000, f"BIP INICIAL {i}/3")
        if i < 3:
            time.sleep(0.18)

def sequencia_encerramento():
    for i in range(1, 4):
        tocar_tom(0.25, 1000, f"BIP FINAL {i}/3")
        time.sleep(0.18)
    tocar_tom(0.8, 800, "BIP LONGO FINAL")

def pronunciar_texto(texto):
    print(f"\n[SÍNTESE VOCAL TTS] {texto}\n")
    if shutil.which("termux-tts-speak") is not None:
        subprocess.run(["termux-tts-speak", "-l", "pt-BR", "-r", "1.05", texto], check=False)
    else:
        print("[AVISO TTS] Instale o pacote 'termux-api' e o aplicativo Termux:API no Android.")

def leitura_em_cascata(alvo=None, ler_linhas_em_voz=False, atraso_linha=0.12):
    print("=== [PROTOCOLO_APURACAO_AUDIO_TERMUX] ===")
    print("=== [PROTOCOLO_LEITURA_CASCATA_VORTEX] ===")
    
    sequencia_abertura()

    if alvo and os.path.isfile(alvo):
        arquivos = [alvo]
    else:
        arquivos = sorted(
            glob.glob(os.path.join(DIRETORIO_BASE, "*.txt")) +
            glob.glob(os.path.join(DIRETORIO_BASE, "*.log")) +
            glob.glob(os.path.join(DIRETORIO_BASE, "*.json"))
        )

    if not arquivos:
        aviso = f"Operador {OPERADOR}. Nenhum arquivo encontrado no diretório sistema comercial."
        print(f"[AVISO] {aviso}")
        pronunciar_texto(aviso)
        sequencia_encerramento()
        return

    detalhes_arquivos = []
    total_linhas = 0

    for nivel, caminho in enumerate(arquivos, start=1):
        nome_completo = os.path.basename(caminho)
        nome_base, ext = os.path.splitext(nome_completo)
        tipo_ext = ext.lower().replace(".", "") or "sem extensão"
        
        print(f"\n├── [NÍVEL {nivel}] ARQUIVO: {nome_completo} | TIPO: {tipo_ext.upper()}")

        try:
            with open(caminho, "r", encoding="utf-8", errors="replace") as f:
                linhas = [l.strip() for l in f if l.strip()]

            qtd_linhas = len(linhas)
            total_linhas += qtd_linhas
            detalhes_arquivos.append(
                f"arquivo {nome_base}, do tipo {tipo_ext.upper()}, com {qtd_linhas} linhas"
            )

            for idx, conteudo in enumerate(linhas, start=1):
                prefixo = "└──" if idx == qtd_linhas else "├──"
                print(f"│   {prefixo} [L{idx:03d}] {conteudo}")
                if ler_linhas_em_voz:
                    pronunciar_texto(conteudo)
                time.sleep(atraso_linha)
        except Exception as e:
            print(f"│   └── [ERRO DE LEITURA] {nome_completo}: {e}")
            detalhes_arquivos.append(f"arquivo {nome_base}, com erro de leitura")

    hora_atual = datetime.now().strftime("%H:%M")
    relatorio_arquivos_falado = "; ".join(detalhes_arquivos)
    
    fechamento_vocal = (
        f"Operador {OPERADOR}. Leitura em cascata finalizada às {hora_atual}. "
        f"Foram processados {len(arquivos)} arquivos no diretório sistema comercial, "
        f"totalizando {total_linhas} linhas. "
        f"Relação completa: {relatorio_arquivos_falado}."
    )
    
    pronunciar_texto(fechamento_vocal)
    sequencia_encerramento()

if __name__ == "__main__":
    alvo_cli = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else None
    leitura_em_cascata(alvo=alvo_cli, ler_linhas_em_voz=("--voz-total" in sys.argv))
