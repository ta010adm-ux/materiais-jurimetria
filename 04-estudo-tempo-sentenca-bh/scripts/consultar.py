# Roda SQL no banco do estudo e mostra o resultado em tabela.
# Uso: py consultar.py consultas.sql            (todas as consultas do arquivo)
#      py consultar.py "SELECT ... FROM ..."    (uma consulta)
#      opcional: --banco caminho/do/banco.duckdb (padrão: dados/estudo_bh/jurimetria.duckdb)
import re, sys, duckdb, pandas as pd
args = sys.argv[1:]
banco = "dados/estudo_bh/jurimetria.duckdb"
if "--banco" in args:
    i = args.index("--banco"); banco = args[i + 1]; del args[i:i + 2]
if not args: sys.exit(__doc__ or "Informe um arquivo .sql ou uma consulta entre aspas.")
texto = open(args[0], encoding="utf-8").read() if args[0].lower().endswith(".sql") else args[0]
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 20); pd.set_option("display.max_rows", 60)
con = duckdb.connect(banco, read_only=True)
blocos, atual = [], []
for linha in texto.splitlines():                 # a consulta termina no ";" fora de comentário
    atual.append(linha)
    if re.sub(r"--.*", "", linha).rstrip().endswith(";"):
        blocos.append("\n".join(atual)); atual = []
blocos.append("\n".join(atual))                # última consulta, mesmo sem ";"
blocos = [b for b in blocos if re.sub(r"--[^\n]*", "", b).strip()]
for b in blocos:
    titulo = next((l.strip("- ").strip() for l in reversed(b.strip().splitlines()) if l.strip().startswith("--")
                   and not l.strip().startswith("-- =")), "")
    sql = re.sub(r"--[^\n]*", "", b).strip().rstrip(";")
    print("\n" + "=" * 80 + (f"\n{titulo}" if titulo else "") + f"\n{sql[:200]}{'...' if len(sql) > 200 else ''}\n" + "-" * 80)
    try: print(con.execute(sql).df().to_string(index=False))
    except Exception as e: print("ERRO:", e)
