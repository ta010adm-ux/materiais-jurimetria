# Previsão do tempo até a 1ª sentença para um processo (modelo treinado por modelo_tempo.py).
# Uso: py prever.py <numero_cnj> [pasta] [data_referencia AAAA-MM-DD]
# Procura o processo no banco; se não estiver, nos CSVs e no progresso parcial da coleta (parcial/det_*.jsonl).
import glob, json, os, pickle, re, sys
from datetime import datetime, timedelta
import pandas as pd
import modelo_tempo as mt
from carregar_banco import data, ler

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
if not ARGS: sys.exit("Uso: py prever.py <numero_cnj> [pasta] [data_referencia]")
NUM = re.sub(r"\D", "", ARGS[0])
PASTA = ARGS[1] if len(ARGS) > 1 else "dados/estudo_bh"
HOJE = pd.Timestamp(ARGS[2]) if len(ARGS) > 2 else pd.Timestamp.today().normalize()

def achar_registro():
    for arq in sorted(glob.glob(f"{PASTA}/parcial/det_*.jsonl"), reverse=True):
        for linha in open(arq, encoding="utf-8"):
            if NUM in linha:
                d = json.loads(linha); return d.get("_source", d)
    for arq in sorted(glob.glob(f"{PASTA}/bh3_*.csv"), reverse=True):
        d = pd.read_csv(arq, dtype=str)
        d = d[d["numeroProcesso"] == NUM]
        if len(d): return {k: ler(v) if k in ("movimentos", "orgaoJulgador", "classe") else v for k, v in d.iloc[0].items()}
    return None

reg = achar_registro()
if reg is None: sys.exit(f"Processo {NUM} não encontrado nos dados coletados em {PASTA}.")
if not os.path.exists(f"{PASTA}/modelo_tempo.pkl"): sys.exit("Modelo não treinado: rode antes  py modelo_tempo.py " + PASTA)
mod = pickle.load(open(f"{PASTA}/modelo_tempo.pkl", "rb")); m, cov = mod["modelo"], mod["cov"]

aj = data(reg["dataAjuizamento"])
movs = sorted(reg["movimentos"] or [], key=lambda x: str(x.get("dataHora")))
dia = lambda x: (data(x["dataHora"]) - aj).days
codigos = {}
for x in movs: codigos.setdefault(int(x["codigo"]), []).append(max(dia(x), 0))
cond = {"conciliacao": (12624, 12740), "saneado": (12387,), "aij": (12750,), "tutela": (785, 792)}
r = {f"t_{n}": min([t for c in cs for t in codigos.get(c, [])], default=None) for n, cs in cond.items()}
r["susp"] = [(max(dia(x), 0), int(x["codigo"]) == mt.SUSPENDE) for x in movs if int(x["codigo"]) in (mt.SUSPENDE, mt.RETOMA)]
vara = " ".join(str((reg.get("orgaoJulgador") or {}).get("nome", "")).split()).replace(" da comarca de", " da Comarca de")
r["vara_g"] = vara.replace(" da Comarca de Belo Horizonte", "")
r["classe_g"] = (reg.get("classe") or {}).get("nome", "")
if r["classe_g"] not in ("Procedimento Comum Cível", "Cumprimento de sentença"): r["classe_g"] = "Outras classes"
if f"vara_g_{r['vara_g']}" not in cov and r["vara_g"] != "2ª Vara Cível": r["vara_g"] = "Outras varas"
sentencas = [x for x in movs if int(x["codigo"]) in (219, 220, 221, 466, 454, 463, 11402, 11403, 11406, 11407, 11408, 11409, 11795, 14099)]

t = (HOJE - pd.Timestamp(aj)).days
ult = max((data(x["dataHora"]) for x in movs), default=None)
print(f"Processo {ARGS[0]} | {vara} | {(reg.get('classe') or {}).get('nome', '')}")
print(f"Ajuizado em {aj:%d/%m/%Y}; hoje ({HOJE:%d/%m/%Y}) completa {t} dias. Último movimento nos dados: {ult:%d/%m/%Y}.")
if sentencas:
    sys.exit(f"Já tem sentença: {sentencas[0]['nome']} em {data(sentencas[0]['dataHora']):%d/%m/%Y}.")
fase = {k: v for k, v in mt.estado(r, t).items()}
print("Fase considerada: " + ", ".join(f"{k} {'sim' if v else 'não'}" for k, v in fase.items()))
print("\nProbabilidade de a 1ª sentença sair (mantida a fase atual):")
for h in mt.HORIZONTES:
    print(f"  em até {h // 30:>2} meses (até {(HOJE + timedelta(days=h)):%d/%m/%Y}): {mt.prob_sentenca(m, cov, r, t, h):.0%}")
md = mt.mediana_restante(m, cov, r, t)
print(f"Mediana prevista do que falta: {md} dias (por volta de {(HOJE + timedelta(days=md)):%m/%Y})." if md else
      "Mediana prevista do que falta: acima de 10 anos (fora do alcance dos dados).")
print("\nLeitura: probabilidades das varas cíveis de BH para processos na mesma fase, não juízo sobre o caso. "
      "Acerto do modelo na validação: C-index ~0,64 (0,5 = acaso). Mudança de fase (perícia, audiência, suspensão) muda a previsão.")
