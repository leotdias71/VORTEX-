import json, os, subprocess, datetime

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
SHORTS_DIR = os.path.join(BASE_DIR, "shorts")

def create_manifest(titulo, segmentos):
    manifest = {
        "canal": "leotdias",
        "formato": "9:16_1080x1920_30fps",
        "criado_em": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "titulo": titulo,
        "segmentos": segmentos
    }
    m_path = os.path.join(SHORTS_DIR, "manifest_ativo.json")
    with open(m_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return m_path

def build_audio_cmd(input_wav, output_wav):
    return (
        f'echo "=== [PROTOCOLO_APURACAO_AUDIO_TERMUX] ===" && '
        f'play -n synth 0.5 sin 1000 && '
        f'ffmpeg -y -i "{input_wav}" -ac 1 -ar 16000 -af "highpass=f=150,lowpass=f=3500,loudnorm=I=-14:TP=-1.5:LRA=11" "{output_wav}" && '
        f'play -n synth 0.5 sin 1000'
    )

if __name__ == "__main__":
    p = create_manifest("Vortex_Short_01", [{"t_inicio": 0, "t_fim": 5, "texto": "Arquitetura Modular no Termux."}])
    print(f"[SHORTS-PIPELINE] Manifesto gerado em: {p}")
