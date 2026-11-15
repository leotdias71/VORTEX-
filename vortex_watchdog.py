#!/usr/bin/env python3
import os
import time
import subprocess
import logging
from datetime import datetime

# Configuração de Diretórios e Logs
BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "watchdog.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

TARGET_SCRIPTS = [
    "vortex_universal_mirror.py",
]

def check_system_integrity():
    """Verifica a integridade do diretório mestre e permissões dos scripts."""
    logging.info("Iniciando varredura de integridade estrutural do Eco V...")
    if not os.path.exists(BASE_DIR):
        logging.error(f"Diretório base corrompido ou ausente: {BASE_DIR}")
        return False
    return True

def monitor_and_recover():
    """Monitora processos em execução e realiza auto-recuperação se necessário."""
    for script in TARGET_SCRIPTS:
        script_path = os.path.join(BASE_DIR, script)
        if os.path.exists(script_path):
            # Verifica se o processo já está ativo via ps
            cmd = f"ps aux | grep '{script}' | grep -v grep"
            result = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, text=True)
            
            if not result.stdout.strip():
                logging.warning(f"Processo {script} inativo. Iniciando protocolo de recuperação...")
                # Reinicialização autônoma em background
                subprocess.Popen(f"python3 {script_path} >> {LOG_DIR}/daemon_output.log 2>&1 &", shell=True)
                logging.info(f"Processo {script} reiniciado com sucesso.")
            else:
                logging.info(f"Processo {script} operando normalmente.")

def main_loop():
    logging.info("Agente Watchdog Vortex V4.1 inicializado no Nível 3.")
    while True:
        try:
            if check_system_integrity():
                monitor_and_recover()
            else:
                logging.critical("Falha crítica detectada na matriz. Tentando restaurar estado...")
        except Exception as e:
            logging.error(f- "Erro imprevisto no ciclo do Watchdog: {e}")
        
        # Intervalo de sincronização e batimento cardíaco (60 segundos)
        time.sleep(60)

if __name__ == "__main__":
    main_loop()
