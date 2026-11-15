import hashlib, json
G={(1,1,1,1):("Via","Dado Público","Mapeamento","Baixo"),(2,2,2,2):("Populus","Dado Institucional","Integridade","Baixo"),(2,1,1,2):("Conjunctio","Dado Compartilhado","Auditoria","Médio"),(1,2,2,1):("Carcer","Dado Pessoal Sensível","Criptografia","Alto"),(1,2,1,1):("Fortuna Major","Ativo Alto Valor","Monitoramento","Crítico"),(1,1,2,1):("Fortuna Minor","Dado Processual","Validação","Médio"),(2,2,1,1):("Acquisitio","Base Estratégica","Acesso","Alto"),(1,1,2,2):("Amissio","Dado Expirado","Expurgo","Médio"),(2,1,2,2):("Laetitia","Comunicação","Catalogação","Baixo"),(2,2,1,2):("Tristitia","Log de Erro","Análise","Alto"),(1,2,1,2):("Puella","Interface","Consentimento","Baixo"),(2,1,2,1):("Puer","Transação Financeira","Teste Carga","Médio"),(2,1,1,1):("Albus","Dado Anonimizado","Inspeção","Inofensivo"),(1,1,1,2):("Rubeus","Alerta Privacidade","Ajuste","Alto"),(1,2,2,2):("Caput Draconis","Novo Ativo","Avaliação","Médio"),(2,2,2,1):("Cauda Draconis","Fim Ciclo Vida","Descarte","Baixo")}
def analisar_objeto_auditoria(o):
    h=hashlib.sha256(o.encode()).hexdigest()
    t=tuple(1 if int(h[i*8:(i+1)*8],16)%2==1 else 2 for i in range(4))
    r=G.get(t,("Conjunctio","Manual","Revisão","Médio"))
    return {"alvo_hash":h[:16],"tetragrama_binario":list(t),"figura":r[0],"categoria_lgpd":r[1],"acao_auditoria":r[2],"nivel_risco":r[3]}
if __name__=='__main__':
    amostras=["192.168.1.1:8080/servidor_interno","registro_usuario_cpf_e_email","https://kwai-video.com/p/4CuGPuqT","consulta_tabela_banco_de_dados"]
    print(json.dumps([analisar_objeto_auditoria(a) for a in amostras],indent=2,ensure_ascii=False))
