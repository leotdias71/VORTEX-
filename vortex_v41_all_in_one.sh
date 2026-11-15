#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR="$PREFIX/opt/sistema_comercial"
mkdir -p "$TARGET_DIR" && cd "$TARGET_DIR" || exit 1
cat << 'PY1' > kwai_extractor.py
import urllib.request, urllib.parse, re, json
def extract_kwai_metadata(url: str) -> dict:
    headers = {'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36'}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8', errors='ignore')
        title = re.search(r'<meta\s+property="og:title"\s+content="([^"]+)"', html)
        return {'original_url': url, 'title': title.group(1) if title else "OK", 'status': 'sucesso'}
    except Exception as e:
        return {'original_url': url, 'error': str(e), 'status': 'falha'}
if __name__ == '__main__':
    urls = ["https://kwai-video.com/p/4CuGPuqT", "https://kwai-video.com/p/H7SCSGE8", "https://kwai-video.com/p/PrjfCCuf", "https://kwai-video.com/p/iJCAACiZ", "https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([extract_kwai_metadata(u) for u in urls], indent=2, ensure_ascii=False))
PY1
cat << 'PY2' > geomancia_engine.py
import hashlib, json
GEOMANTIC_FIGURES = {(1,1,1,1): "Via", (2,2,2,2): "Populus", (1,2,1,1): "Fortuna Major", (1,1,1,2): "Rubeus"}
def process_url_geomancy(url: str) -> dict:
    digest = hashlib.sha256(url.encode('utf-8')).hexdigest()
    tetragram = [1 if (int(digest[i*8:(i+1)*8], 16) % 2 == 1) else 2 for i in range(4)]
    return {"url": url, "tetragrama": tetragram, "figura": GEOMANTIC_FIGURES.get(tuple(tetragram), "Analisado")}
if __name__ == '__main__':
    urls = ["https://kwai-video.com/p/4CuGPuqT", "https://kwai-video.com/p/H7SCSGE8", "https://kwai-video.com/p/PrjfCCuf", "https://kwai-video.com/p/iJCAACiZ", "https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([process_url_geomancy(u) for u in urls], indent=2, ensure_ascii=False))
PY2
cat << 'SH1' > run_pipeline.sh
python3 kwai_extractor.py > kwai_metadata.json
python3 geomancia_engine.py > geomancia_results.json
SH1
chmod +x *.sh *.py
python3 -m py_compile kwai_extractor.py geomancia_engine.py
bash run_pipeline.sh
echo "Restauração Mestra Concluída."
