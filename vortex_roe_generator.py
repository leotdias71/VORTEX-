import os
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"

def generate_roe_document():
    print(f"[{datetime.now()}] [VORTEX LEGAL/OPS] Gerando Termo de Autorização e Rules of Engagement...")
    
    roe_template = f"""# TERMO DE AUTORIZAÇÃO DE AUDITORIA E REGRAS DE ENGAJAMENTO (RULES OF ENGAGEMENT)
**Data de Emissão:** {datetime.now().strftime('%d/%m/%Y')}
**Consultor / Auditor Responsável:** Leonardo Teodoro (Operador Ecossistema Vortex)

---

## 1. OBJETO E FINALIDADE
O presente instrumento tem por finalidade autorizar formalmente o **Consultor Responsável** a executar testes de análise de segurança, varredura de portas, identificação de serviços (Banner Grabbing) e avaliação de vulnerabilidades exclusivamente nos ativos digitais listados na Cláusula 2.

## 2. ESCOPO AUTORIZADO (ALVOS)
Ficam estritamente autorizados para auditoria técnica os seguintes endereços IP, domínios ou subdomínios pertencentes à **CONTRATANTE**:
- **Domínio(s) Principal(is):** `[INSERIR DOMÍNIO DO CLIENTE EX: empresa.com.br]`
- **Faixa de IP(s) / Servidor(es):** `[INSERIR IP PÚBLICO OU HOST EX: 192.168.1.10]`
- **Exclusões (Fora de Escopo):** `[INSERIR SISTEMAS QUE NÃO DEVEM SER TOCADOS]`

## 3. JANELA DE EXECUÇÃO E LIMITES OPERACIONAIS
- **Período Autorizado:** De `[DATA INÍCIO]` até `[DATA FIM]`, entre `[HORÁRIO INÍCIO]` e `[HORÁRIO FIM]`.
- **Restrições Técnicas:** Ficam vedados testes de Negação de Serviço (DoS/DDoS), destruição ou alteração de dados em produção e engenharia social não acordada previamente.

## 4. CONFIDENCIALIDADE E ENTREGA DE LAUDO (NDA)
Todas as vulnerabilidades, falhas de configuração ou exposições de portas identificadas durante a execução serão mantidas em sigilo absoluto e entregues exclusivamente à **CONTRATANTE** por meio de Relatório Técnico Executivo (`vortex_audit_report.md`).

## 5. ASSINATURAS E CONCORDÂNCIA
Ao assinar este termo, o representante legal da **CONTRATANTE** declara possuir plena autoridade administrativa e legal sobre os ativos descritos na Cláusula 2, isentando o auditor de responsabilidade civil ou criminal decorrente da execução técnica dentro dos limites aqui estipulados.

____________________________________________________
**Representante Legal da Contratante**
Nome:
CPF/CNPJ:
Cargo:

____________________________________________________
**Auditor de Segurança da Informação**
Nome: Leonardo Teodoro
"""

    output_path = os.path.join(TARGET_DIR, "MODELO_CONTRATO_ROE_CLIENTE.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(roe_template)
        
    print(f"[OK] Documento gerado com sucesso em: {output_path}")
    print("[DICA] Para visualizar no Termux, digite: cat $PREFIX/opt/sistema_comercial/MODELO_CONTRATO_ROE_CLIENTE.md")

if __name__ == "__main__":
    generate_roe_document()
