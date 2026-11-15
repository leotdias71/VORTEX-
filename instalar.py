import os, json, hashlib, urllib.request, re

f1 = "kwai_extractor.py"
f2 = "geomancia_engine.py"
f3 = "vortex_grc_auditoria.py"
f4 = "vortex_table_formatter.py"
f5 = "run_pipeline.sh"

c1 = """import json, re, urllib.request
def extract_kwai_metadata(u):
    try:
        r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
        h=urllib.request.urlopen(r,timeout=10).read().decode('utf-8','ignore')
        t=re.search(r'<meta\\s+property="og:title"\\s+content="([^"]+)"',h)
        return {'url':u,'titulo':t.group(1) if t else "OK",'status':'sucesso'}
    except Exception as e: return {'url':u,'erro':str(e),'status':'falha'}
if __name__=='__main__':
    urls=["https://kwai-video.com/p/4CuGPuqT","https://kwai-video.com/p/H7SCSGE8","https://kwai-video.com/p/PrjfCCuf","https://kwai-video.com/p/iJCAACiZ","https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([extract_kwai_metadata(u) for u in urls],indent=2,ensure_ascii=False))
"""

c2 = """import hashlib, json
F={(1,1,1,1):("Via","Terra","Mudança"),(2,2,2,2):("Populus","Água","Viralização"),(2,1,1,2):("Conjunctio","Ar","União"),(1,2,2,1):("Carcer","Terra","Restrição"),(1,2,1,1):("Fortuna Major","Fogo","Relevância"),(1,1,2,1):("Fortuna Minor","Fogo","Sucesso"),(2,2,1,1):("Acquisitio","Ar","Ganho"),(1,1,2,2):("Amissio","Fogo","Perda"),(2,1,2,2):("Laetitia","Ar","Alegria"),(2,2,1,2):("Tristitia","Terra","Crítico"),(1,2,1,2):("Puella","Ar","Estética"),(2,1,2,1):("Puer","Fogo","Conflito"),(2,1,1,1):("Albus","Água","Clareza"),(1,1,1,2):("Rubeus","Fogo","Alerta"),(1,2,2,2):("Caput Draconis","Misto","Entrada"),(2,2,2,1):("Cauda Draconis","Misto","Descarte")}
def process_url_geomancy(u):
    h=hashlib.sha256(u.encode()).hexdigest()
    t=tuple(1 if int(h[i*8:(i+1)*8],16)%2==1 else 2 for i in range(4))
    f=F.get(t,("Indefinido","N/A","N/A"))
    return {"url":u,"tetragrama_binario":list(t),"figura":f[0],"elemento":f[1],"diagnostico":f[2]}
if __name__=='__main__':
    urls=["https://kwai-video.com/p/4CuGPuqT","https://kwai-video.com/p/H7SCSGE8","https://kwai-video.com/p/PrjfCCuf","https://kwai-video.com/p/iJCAACiZ","https://kwai-video.com/p/DcoC0DVQv"]
    print(json.dumps([process_url_geomancy(u) for u in urls],indent=2,ensure_ascii=False))
"""

c3 = """import hashlib, json
G={(1,1,1,1):("Via","Dado Público","Mapeamento","Baixo"),(2,2,2,2):("Populus","Dado Institucional","Integridade","Baixo"),(2,1,1,2):("Conjunctio","Dado Compartilhado","Auditoria","Médio"),(1,2,2,1):("Carcer","Dado Pessoal Sensível","Criptografia","Alto"),(1,2,1,1):("Fortuna Major","Ativo Alto Valor","Monitoramento","Crítico"),(1,1,2,1):("Fortuna Minor","Dado Processual","Validação","Médio"),(2,2,1,1):("Acquisitio","Base Estratégica","Acesso","Alto"),(1,1,2,2):("Amissio","Dado Expirado","Expurgo","Médio"),(2,1,2,2):("Laetitia","Comunicação","Catalogação","Baixo"),(2,2,1,2):("Tristitia","Log de Erro","Análise","Alto"),(1,2,1,2):("Puella","Interface","Consentimento","Baixo"),(2,1,2,1):("Puer","Transação Financeira","Teste Carga","Médio"),(2,1,1,1):("Albus","Dado Anonimizado","Inspeção","Inofensivo"),(1,1,1,2):("Rubeus","Alerta Privacidade","Ajuste","Alto"),(1,2,2,2):("Caput Draconis","Novo Ativo","Avaliação","Médio"),(2,2,2,1):("Cauda Draconis","Fim Ciclo Vida","Descarte","Baixo")}
def analisar_objeto_auditoria(o):
    h=hashlib.sha256(o.encode()).hexdigest()
    t=tuple(1 if int(h[i*8:(i+1)*8],16)%2==1 else 2 for i in range(4))
    r=G.get(t,("Conjunctio","Manual","Revisão","Médio"))
    return {"alvo_hash":h[:16],"tetragrama_binario":list(t),"figura":r[0],"categoria_lgpd":r[1],"acao_auditoria":r[2],"nivel_risco":r[3]}
if __name__=='__main__':
    amostras=["192.168.1.1:8080/servidor_interno","registro_usuario_cpf_e_email","https://kwai-video.com/p/4CuGPuqT","consulta_tabela_banco_de_dados"]
    print(json.dumps([analisar_objeto_auditoria(a) for a in amostras],indent=2,ensure_ascii=False))
"""

c4 = """import json, sys
if not sys.stdin.isatty():
    data=json.loads(sys.stdin.read())
    print("="*68)
    print(f"{'URL / ALVO':<30} | {'FIGURA':<15} | {'DIAGNÓSTICO / AÇÃO'}")
    print("="*68)
    for i in data:
        t=i.get("url",i.get("alvo_hash","N/A"))
        td=("..."+t[-27:]) if len(t)>30 else t
        fg=i.get("figura","N/A")
        dg=i.get("diagnostico",i.get("acao_auditoria","N/A"))
        print(f"{td:<30} | {fg:<15} | {dg}")
    print("="*68)
"""

c5 = """#!/data/data/com.termux/files/usr/bin/bash
cd $PREFIX/opt/sistema_comercial
python3 geomancia_engine.py | python3 vortex_table_formatter.py
python3 vortex_grc_auditoria.py | python3 vortex_table_formatter.py
"""

open(f1, "w").write(c1)
open(f2, "w").write(c2)
open(f3, "w").write(c3)
open(f4, "w").write(c4)
open(f5, "w").write(c5)
print("=== INSTALAÇÃO CONCLUÍDA COM SUCESSO ===")
