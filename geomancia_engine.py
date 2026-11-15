import hashlib, json
F={(1,1,1,1):("Via","Terra","Mudança"),(2,2,2,2):("Populus","Água","Viralização"),(2,1,1,2):("Conjunctio","Ar","União"),(1,2,2,1):("Carcer","Terra","Restrição"),(1,2,1,1):("Fortuna Major","Fogo","Relevância"),(1,1,2,1):("Fortuna Minor","Fogo","Sucesso"),(2,2,1,1):("Acquisitio","Ar","Ganho"),(1,1,2,2):("Amissio","Fogo","Perda"),(2,1,2,2):("Laetitia","Ar","Alegria"),(2,2,1,2):("Tristitia","Terra","Crítico"),(1,2,1,2):("Puella","Ar","Estética"),(2,1,2,1):("Puer","Fogo","Conflito"),(2,1,1,1):("Albus","Água","Clareza"),(1,1,1,2):("Rubeus","Fogo","Alerta"),(1,2,2,2):("Caput Draconis","Misto","Entrada"),(2,2,2,1):("Cauda Draconis","Misto","Descarte")}
def process_url_geomancy(u):
    h=hashlib.sha256(u.encode()).hexdigest()
    t=tuple(1 if int(h[i*8:(i+1)*8],16)%2==1 else 2 for i in range(4))
    f=F.get(t,("Indefinido","N/A","N/A"))
    return {"url":u,"tetragrama_binario":list(t),"figura":f[0],"elemento":f[1],"diagnostico":f[2]}
if __name__=='__main__':
    urls=["https://kwai-video.com/p/4CuGPuqT","https://kwai-video.com/p/H7SCSGE8","https://kwai-video.com/p/PrjfCCuf","https://kwai-video.com/p/iJCAACiZ","https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([process_url_geomancy(u) for u in urls],indent=2,ensure_ascii=False))
