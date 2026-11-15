import json, sys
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
