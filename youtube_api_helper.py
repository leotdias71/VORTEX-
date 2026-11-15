#!/usr/bin/env python3
import os, sys, json, urllib.request, urllib.parse

CONFIG_FILE = os.path.expandvars("$PREFIX/opt/sistema_comercial/youtube_config.json")

def get_channel_stats(api_key, channel_id):
    url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={channel_id}&key={api_key}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            if "items" in data and len(data["items"]) > 0:
                item = data["items"][0]
                snippet = item.get("snippet", {})
                stats = item.get("statistics", {})
                return {
                    "title": snippet.get("title", "N/A"),
                    "subscriberCount": stats.get("subscriberCount", "0"),
                    "viewCount": stats.get("viewCount", "0"),
                    "videoCount": stats.get("videoCount", "0")
                }
            return {"error": "Canal não encontrado ou API Key inválida."}
    except Exception as e:
        return {"error": str(e)}

def main():
    print("====================================================")
    print("    VORTEX v4.1 - YOUTUBE DATA API HELPER           ")
    print("====================================================")
    
    if not os.path.exists(CONFIG_FILE):
        sample_config = {
            "api_key": "SUA_CHAVE_API_AQUI",
            "channel_id": "SEU_ID_DE_CANAL_AQUI"
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(sample_config, f, indent=4)
        print(f"[!] Arquivo de configuração criado em: {CONFIG_FILE}")
        print("[!] Insira sua API Key para ativar as consultas.")
        return

    try:
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
        api_key = config.get("api_key")
        channel_id = config.get("channel_id")
        
        if not api_key or api_key == "SUA_CHAVE_API_AQUI":
            print("[!] Configure uma API Key válida no arquivo youtube_config.json.")
            return

        print(f"[-] Consultando métricas do Canal ID: {channel_id}...")
        channel_data = get_channel_stats(api_key, channel_id)
        if "error" in channel_data:
            print(f"[X] Erro: {channel_data['error']}")
        else:
            print(f"  • Nome do Canal:      {channel_data['title']}")
            print(f"  • Inscritos Totais:   {channel_data['subscriberCount']}")
            print(f"  • Visualizações:     {channel_data['viewCount']}")
            print(f"  • Total de Vídeos:    {channel_data['videoCount']}")
            
    except Exception as e:
        print(f"[X] Erro de execução: {e}")

if __name__ == "__main__":
    main()
