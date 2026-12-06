# Roda um estudo inteiro, na ordem certa, a partir do estudo.json.
#   py rodar_estudo.py estudos/<estudo>.json                 -> todas as etapas
#   py rodar_estudo.py estudos/<estudo>.json --sem-datajud   -> pula a descoberta pelos filtros do DataJud (ex.: coleta antiga ainda rodando)
#   py rodar_estudo.py estudos/<estudo>.json --so-banco      -> só recria o banco e roda a análise
# Etapas:
#   1. DJEN descobre processos pelas partes, termos e OAB do estudo
#   2. DataJud descobre processos pelos filtros (grau, município, assunto, classe, período)
#   3. DataJud completa, pelo número, os processos que só o DJEN achou (movimentos e datas)
#   4. DJEN completa os processos do universo com todas as intimações (partes, advogados, texto)
#   5. Banco (carregar_banco.py) e análise (analisar_bh.py: integridade, tempo, gráficos, Cox, modelo preditivo)
# Cada etapa retoma de onde parou; se uma falhar por indisponibilidade do servidor, rode o mesmo comando mais tarde.
import subprocess, sys
from comum import carregar_estudo

if len(sys.argv) < 2: sys.exit("Uso: py rodar_estudo.py estudos/<estudo>.json [--sem-datajud] [--so-banco]")
ARQ = sys.argv[1]; E = carregar_estudo(ARQ); py = sys.executable
etapas = []
if "--so-banco" not in sys.argv:
    if E["djen"].get("partes") or E["djen"].get("termos") or E["djen"].get("advogados"):
        etapas.append(("1. DJEN: descobrir", [py, "coletar_djen.py", ARQ]))
    if "--sem-datajud" not in sys.argv and E["datajud"]:
        etapas.append(("2. DataJud: descobrir pelos filtros", [py, "coletar_datajud.py", ARQ]))
    if E["djen"].get("partes") or E["djen"].get("termos") or E["djen"].get("advogados"):
        etapas.append(("3. DataJud: completar pelo número", [py, "coletar_datajud.py", ARQ, "--numeros"]))
        etapas.append(("4. DJEN: completar com as intimações", [py, "coletar_djen.py", ARQ, "--completar"]))
etapas.append(("5a. Banco", [py, "carregar_banco.py", ARQ]))
etapas.append(("5b. Análise", [py, "analisar_bh.py", str(E["_pasta"])]))

for nome, cmd in etapas:
    print(f"\n=== {nome} ===", flush=True)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"\nA etapa '{nome}' parou (código {r.returncode}). O progresso está salvo: rode o mesmo comando de novo mais tarde.")
        sys.exit(r.returncode)
print("\nEstudo concluído. Resultados em", E["_pasta"])
