import os
import tarfile
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
BACKUP_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial/backups"

def package_vortex_ecosystem():
    print(f"[{datetime.now()}] [ARA] Iniciando empacotamento do ecossistema Vortex...")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"vortex_v4.1_backup_{timestamp_str}.tar.gz"
    archive_path = os.path.join(BACKUP_DIR, archive_name)
    
    files_to_pack = [
        "delta_register_sim.py",
        "delta_alu_sim.py",
        "delta_riscv_decoder.py",
        "vortex_watcher.py",
        "vortex_daemon.py",
        "vortex_global_state.json"
    ]
    
    with tarfile.open(archive_path, "w:gz") as tar:
        for file in files_to_pack:
            file_path = os.path.join(TARGET_DIR, file)
            if os.path.exists(file_path):
                tar.add(file_path, arcname=file)
                print(f" -> Adicionado ao pacote: {file}")
            else:
                print(f" -> Aviso: Arquivo {file} não encontrado para compactação.")
                
    print(f"[SYNC] Backup gerado com sucesso em: {archive_path}")

if __name__ == "__main__":
    package_vortex_ecosystem()
