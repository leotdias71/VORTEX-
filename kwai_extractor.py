import json, re, urllib.request
def extract_kwai_metadata(u):
    try:
        r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
        h=urllib.request.urlopen(r,timeout=10).read().decode('utf-8','ignore')
        t=re.search(r'<meta\s+property="og:title"\s+content="([^"]+)"',h)
        return {'url':u,'titulo':t.group(1) if t else "OK",'status':'sucesso'}
    except Exception as e: return {'url':u,'erro':str(e),'status':'falha'}
if __name__=='__main__':
    urls=["https://kwai-video.com/p/4CuGPuqT","https://kwai-video.com/p/H7SCSGE8","https://kwai-video.com/p/PrjfCCuf","https://kwai-video.com/p/iJCAACiZ","https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([extract_kwai_metadata(u) for u in urls],indent=2,ensure_ascii=False))
