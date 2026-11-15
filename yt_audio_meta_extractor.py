import os
import sys
import json
import subprocess

def extract_media_and_metadata(url):
    target_dir = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    os.makedirs(target_dir, exist_ok=True)
    
    meta_file = os.path.join(target_dir, "metadata.json")
    audio_file = os.path.join(target_dir, "audio_16k_mono.wav")

    print("[*] Extraindo metadados JSON...")
    cmd_meta = ["yt-dlp", "--dump-json", "--no-warnings", url]
    result = subprocess.run(cmd_meta, capture_output=True, text=True)
    
    if result.returncode == 0:
        with open(meta_file, "w", encoding="utf-8") as f:
            f.write(result.stdout)
        print(f"[+] Metadados salvos em: {meta_file}")
    else:
        print(f"[-] Erro ao extrair metadados: {result.stderr}")
        return

    print("[*] Baixando e convertendo áudio para 16kHz Mono...")
    cmd_audio = [
        "yt-dlp", "-f", "bestaudio",
        "--extract-audio", "--audio-format", "wav",
        "--postprocessor-args", "ffmpeg:-ac 1 -ar 16000",
        "-o", audio_file, url
    ]
    subprocess.run(cmd_audio, check=True)
    print(f"[+] Áudio processado salvo em: {audio_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python yt_audio_meta_extractor.py <URL_YOUTUBE>")
        sys.exit(1)
    extract_media_and_metadata(sys.argv[1])
