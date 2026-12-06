"""Reproduz os números do relatório sobre Lei de Usura e financiamento estudantil no TJMG.

Uso: python scripts/analisar.py   (a partir da pasta do estudo)
Saída: resultados/taxas_por_grupo.csv, resultados/restituicao_por_ano.csv e resultados/fig_grupos.png
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import fisher_exact

PASTA = Path(__file__).resolve().parent.parent
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)


def wilson(k, n, z=1.96):
    """Intervalo de confiança de 95% de Wilson para k sucessos em n."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, c - m), min(1.0, c + m)


d = pd.read_csv(PASTA / "dados" / "acordaos_classificados.csv")
assert d["CNJ"].is_unique, "há acórdãos repetidos"

print("Acórdãos por grupo:")
print(d["Grupo"].value_counts().to_string(), "\n")

linhas = []
for grupo in ["A não-SFN", "B estudantil"]:
    x = d[(d["Grupo"] == grupo) & d["Resultado"].notna()]
    n = len(x)
    fav = int((x["Resultado"] == "Favorável").sum())
    par = int((x["Resultado"] == "Parcial").sum())
    des = n - fav - par
    acolhe = fav + par            # parcial conta como vitória
    exito = fav + par / 2         # parcial conta como meia vitória
    a_lo, a_hi = wilson(acolhe, n)
    e_lo, e_hi = wilson(exito, n)
    linhas.append({
        "grupo": grupo, "n": n, "favoravel": fav, "parcial": par, "desfavoravel": des,
        "acolhimento": round(acolhe / n, 3), "acolhimento_ic_inf": round(a_lo, 3), "acolhimento_ic_sup": round(a_hi, 3),
        "exito": round(exito / n, 3), "exito_ic_inf": round(e_lo, 3), "exito_ic_sup": round(e_hi, 3),
    })
taxas = pd.DataFrame(linhas)
taxas.to_csv(RES / "taxas_por_grupo.csv", index=False)
print(taxas.to_string(index=False), "\n")

tabela = [[r["favoravel"] + r["parcial"], r["desfavoravel"]] for r in linhas]
_, p = fisher_exact(tabela)
print(f"Teste exato de Fisher (acolhimento A x B): p = {p:.4f}\n")

rest = pd.crosstab(d["Ano"], d["Restituição"])
rest.to_csv(RES / "restituicao_por_ano.csv")
print("Restituição por ano:\n", rest.to_string(), "\n")

print("Leitura por grupo:\n", pd.crosstab(d["Grupo"], d["Leitura"]).to_string())

# Figura: acolhimento com IC 95%
fig, ax = plt.subplots(figsize=(7, 2.6), dpi=200)
cores = ["#2a6f97", "#c0763a"]
for i, r in enumerate(linhas):
    v, lo, hi = 100 * r["acolhimento"], 100 * r["acolhimento_ic_inf"], 100 * r["acolhimento_ic_sup"]
    ax.barh(i, v, color=cores[i], height=0.5)
    ax.errorbar(v, i, xerr=[[v - lo], [hi - v]], color="#222", capsize=4, lw=1.4)
    ax.text(hi + 2, i, f"{v:.0f}%  (IC {lo:.0f}–{hi:.0f}%)", va="center", fontsize=9)
ax.set_yticks([0, 1])
ax.set_yticklabels([f"A – credor fora do SFN (n={linhas[0]['n']})", f"B – financiamento estudantil (n={linhas[1]['n']})"], fontsize=9)
ax.invert_yaxis()
ax.set_xlim(0, 125)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel("Acolhimento do pedido (favorável + parcial), %", fontsize=9)
ax.axvline(50, color="#999", ls=":", lw=1)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig(RES / "fig_grupos.png")
print("\nArquivos salvos em", RES)
