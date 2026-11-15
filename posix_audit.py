import os
import stat
import json

DIR_BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
RELATORIO_OUTPUT = os.path.join(DIR_BASE, "relatorio_posix.json")

def analisar_permissoes():
    if not os.path.exists(DIR_BASE):
        print(f"[-] Diretório {DIR_BASE} não localizado.")
        return

    mecanismos_auditados = []
    
    for raiz, diretarios, arquivos in os.walk(DIR_BASE):
        for arquivo in arquivos:
            caminho_completo = os.path.join(raiz, arquivo)
            try:
                info_stat = os.stat(caminho_completo)
                modo = info_stat.st_mode
                permissao_octal = oct(stat.S_IMODE(modo))
                
                # Checagem de risco: permissão de escrita para outros usuários (World-Writable)
                risco_escrita = bool(modo & stat.S_IWOTH)
                # Checagem de risco: permissão de execução (Executable)
                e_executavel = bool(modo & stat.S_IXUSR)

                status_seguranca = "ALERTA" if risco_escrita else "CONFORME"

                mecanismos_auditados.append({
                    "arquivo": arquivo,
                    "caminho": caminho_completo,
                    "permissao_octal": permissao_octal,
                    "executavel": e_executavel,
                    "gravavel_por_outros": risco_escrita,
                    "status_seguranca": status_seguranca
                })
            except Exception as e:
                mecanismos_auditados.append({
                    "arquivo": arquivo,
                    "erro": str(e)
                })

    relatorio = {
        "agente": "AOSTJ (Agente de Operações de Segurança e Trava Judiciária)",
        "diretorio_auditado": DIR_BASE,
        "total_arquivos": len(mecanismos_auditados),
        "resultados": mecanismos_auditados
    }

    with open(RELATORIO_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, indent=4, ensure_ascii=False)

    print(f"[+] Auditoria POSIX concluída. Relatório salvo em: {RELATORIO_OUTPUT}")

if __name__ == "__main__":
    analisar_permissoes()
