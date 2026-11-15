#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vortex v4.1 - Daemon de Ciclo Contínuo (Background Monitoring)
Caminho: $PREFIX/opt/sistema_comercial/vortex_daemon_loop.py
"""

import socket, hashlib, json, datetime, time, os

GEOMANTIC_MATRIX = {
    (1, 1, 1, 1): {"figura": "Via", "risco": "Baixo", "grc": "Dado Público / Rota Livre", "acao": "Mapeamento de Tráfego"},
    (2, 2, 2, 2): {"figura": "Populus", "risco": "Baixo", "grc": "Dado Institucional", "acao": "Verificação de Integridade"},
    (2, 1, 1, 2): {"figura": "Conjunctio", "risco": "Médio", "grc": "Dado Compartilhado", "acao": "Auditoria de Terceiros"},
    (1, 2, 2, 1): {"figura": "Carcer", "risco": "Alto", "grc": "Dado Pessoal Sensível (LGPD)", "acao": "Criptografia e Restrição"},
    (1, 2, 1, 1): {"figura": "Fortuna Major", "risco": "Crítico", "grc": "Ativo de Alto Valor", "acao": "Monitoramento Prioritário"},
    (1, 1, 2, 1): {"figura": "Fortuna Minor", "risco": "Médio", "grc": "Dado Processual", "acao": "Validação de Conformidade"},
    (2, 2, 1, 1): {"figura": "Acquisitio", "risco": "Alto", "grc": "Base de Dados Estratégica", "acao": "Auditoria de Acesso"},
    (1, 1, 2, 2): {"figura": "Amissio", "risco": "Médio", "grc": "Dado Expirado", "acao": "Expurgo Seguro (Art. 16 LGPD)"},
    (2, 1, 2, 2): {"figura": "Laetitia", "risco": "Baixo", "grc": "Comunicação Pública", "acao": "Catalogação no Inventário"},
    (2, 2, 1, 2): {"figura": "Tristitia", "risco": "Alto", "grc": "Log de Erro / Incidente", "acao": "Análise Profunda de Falhas"},
    (1, 2, 1, 2): {"figura": "Puella", "risco": "Baixo", "grc": "Interface de Usuário", "acao": "Verificação de Termos"},
    (2, 1, 2, 1): {"figura": "Puer", "risco": "Médio", "grc": "Registro Financeiro", "acao": "Teste de Carga e Estresse"},
    (2, 1, 1, 1): {"figura": "Albus", "risco": "Inofensivo", "grc": "Dado Anonimizado", "acao": "Inspeção Passiva"},
    (1, 1, 1, 2): {"figura": "Rubeus", "risco": "Alto", "grc": "Alerta de Privacidade", "acao": "Ajuste de Configuração"},
    (1, 2, 2, 2): {"figura": "Caput Draconis", "risco": "Médio", "grc": "Novo Ativo Cadastrado", "acao": "Avaliação de Impacto (RIPD)"},
    (2, 2, 2, 1): {"figura": "Cauda Draconis", "risco": "Baixo", "grc": "Fim de Ciclo de Vida", "acao": "Descarte Definitivo de Registros"}
}

def avaliar_alvo(alvo_str):
    digest = hashlib.sha256(alvo_str.encode('utf-8')).hexdigest()
    tetragrama = tuple(1 if (int(digest[i*8:(i+1)*8], 16) % 2 == 1) else 2 for i in range(4))
    res = GEOMANTIC_MATRIX.get(tetragrama, {"figura": "Conjunctio", "risco": "Médio", "grc": "Classificação Manual", "acao": "Revisão por Auditor"})
    return {
        "alvo": alvo_str,
        "tetragrama": list(tetragrama),
        "figura": res["figura"],
        "nivel_risco": res["risco"],
        "categoria_lgpd": res["grc"],
        "acao_defensiva": res["acao"]
    }

def executar_ciclo():
    portas = [21, 22, 53, 80, 443, 3306, 8080, 8443, 9090]
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    relatorio_path = f"relatorio_ciclo_{timestamp}.txt"
    
    output = [
        "=" * 75,
        f" VORTEX v4.1 - CICLO DE AUDITORIA CONTÍNUA",
        f" Timestamp: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
        "=" * 75
    ]
    
    for p in portas:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.2)
        aberta = s.connect_ex(('127.0.0.1', p)) == 0
        s.close()
        if aberta:
            item = avaliar_alvo(f"127.0.0.1:{p}")
            output.append(f"Porta      : {item['alvo']} [Aberta]")
            output.append(f"Figura     : {item['figura']} (Tetragrama: {item['tetragrama']})")
            output.append(f"Risco      : {item['nivel_risco']}")
            output.append(f"LGPD / GRC : {item['categoria_lgpd']}")
            output.append(f"Ação Def.  : {item['acao_defensiva']}")
            output.append("-" * 75)
            
    relatorio_texto = "\n".join(output)
    with open(relatorio_path, "w", encoding="utf-8") as f:
        f.write(relatorio_texto)
    print(f"[DAEMON] Ciclo concluído e gravado em: {relatorio_path}")

if __name__ == '__main__':
    print("=== [VORTEX v4.1] Daemon de Ciclo Contínuo Ativado ===")
    executar_ciclo()
