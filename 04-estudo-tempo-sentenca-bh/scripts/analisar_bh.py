# Tempo do ajuizamento à 1ª sentença — varas cíveis de BH (TJMG), 2022-2026
import ast, glob, json, os, sys, re, unicodedata
import numpy as np, pandas as pd
from lifelines import KaplanMeierFitter

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]      # --csv força a leitura dos CSVs brutos
PASTA = ARGS[0] if len(ARGS) > 0 else "dados/estudo_bh"
HOJE = pd.Timestamp(ARGS[1]) if len(ARGS) > 1 else pd.Timestamp.today().normalize()
BANCO = f"{PASTA}/jurimetria.duckdb"                            # criado pelo carregar_banco.py
USAR_BANCO = os.path.exists(BANCO) and "--csv" not in sys.argv
if USAR_BANCO:                                                  # banco mais velho que algum CSV = desatualizado
    csvs = glob.glob(f"{PASTA}/bh3_[0-9][0-9][0-9][0-9]_[0-9][0-9].csv")
    if csvs and max(os.path.getmtime(a) for a in csvs) > os.path.getmtime(BANCO):
        print("AVISO: há CSVs mais novos que o banco. Lendo os CSVs agora; para usar o banco, rode antes: "
              "py carregar_banco.py " + PASTA)
        USAR_BANCO = False

def ler(v):
    if isinstance(v, (list, dict)): return v
    try: return json.loads(v)
    except Exception:
        try: return ast.literal_eval(v)
        except Exception: return None

def norm(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()

def data(s):
    s = str(s)
    if re.fullmatch(r"\d{14}", s): return pd.to_datetime(s, format="%Y%m%d%H%M%S")
    d = pd.to_datetime(s[:19], errors="coerce")
    return d.tz_localize(None) if d is not pd.NaT and d.tzinfo else d

# Sentença = julgamento de mérito, homologação de acordo ou extinção (CPC, arts. 485 e 487)
NAO_SENTENCA = re.compile(r"(julgamento em diligencia|extincao da execucao|cumprimento da sentenca|desistencia de recurso)")
SENTENCA = re.compile(r"^(procedencia|improcedencia|homologacao de transacao|homologacao de acordo|"
                      r"extincao|indeferimento da peticao inicial|desistencia|julgamento|"
                      r"resolucao do merito|sem resolucao|com resolucao|prescricao|decadencia)")

# ---- Integridade dos dados (antes de qualquer filtro) ----
def integridade(d, id_cols, datas=()):
    r = {"linhas": len(d), "colunas": d.shape[1], "duplicados": int(d.duplicated(list(id_cols)).sum()),
         "faltantes_%": (d.isna().mean() * 100).round(1)[lambda s: s > 0].to_dict()}
    for c in datas:
        dd = d[c].apply(data)
        r[f"{c}_invalidas"] = int(dd.isna().sum() - d[c].isna().sum())
        r[f"{c}_min_max"] = (str(dd.min())[:10], str(dd.max())[:10])
    if "grau" in d: r["graus"] = d["grau"].value_counts().to_dict()
    return r
if USAR_BANCO:
    # Lê do banco: limpeza, tipos, órgãos e classificação de sentença já foram feitos na carga (carregar_banco.py)
    import duckdb
    con = duckdb.connect(BANCO, read_only=True)
    bruto = con.execute("SELECT numero_cnj AS numeroProcesso, grau, data_ajuizamento AS dataAjuizamento, "
                    "* EXCLUDE (numero_cnj, grau, data_ajuizamento) FROM processos").df()
    n0 = len(bruto)
    integ = integridade(bruto, ["numeroProcesso", "grau"], datas=["dataAjuizamento"])
    with open(f"{PASTA}/integridade.md", "w", encoding="utf-8") as f:
        f.write("# Integridade dos dados\n\n" + "\n".join(f"- {k}: {v}" for k, v in integ.items()) + "\n")
    print("Fonte: banco", BANCO); print("Integridade:", integ)
    n1 = con.execute("SELECT count(*) FROM processos p JOIN orgaos o ON o.codigo = p.orgao_codigo "
                     "WHERE p.grau = 'G1' AND o.vara_civel_comum").fetchone()[0]
    df = con.execute("SELECT numero_cnj AS numeroProcesso, vara AS orgao, classe AS classe_nome, ano, "
                 "data_ajuizamento AS ajuiz, data_sentenca AS sentenca, tipo_sentenca, evento, financ_estud "
                 "FROM vw_tempo_sentenca").df()
    df["dias"] = (df["sentenca"].fillna(HOJE) - df["ajuiz"]).dt.days.astype(float)
    ruins = (df["dias"] < 0) | df["ajuiz"].isna() | (df["sentenca"] > HOJE)
    df = df[~ruins].copy()
    nomes = df["tipo_sentenca"].value_counts().to_dict()
    df["movimentos"] = None; df["assuntos_l"] = None
else:
    arqs = sorted(glob.glob(f"{PASTA}/bh3_[0-9][0-9][0-9][0-9]_[0-9][0-9].csv"))
    df = pd.concat([d for d in (pd.read_csv(a) for a in arqs) if len(d)], ignore_index=True)
    n0 = len(df)
    integ = integridade(df, ["numeroProcesso", "grau"], datas=["dataAjuizamento"])
    with open(f"{PASTA}/integridade.md", "w", encoding="utf-8") as f:
        f.write("# Integridade dos dados\n\n" + "\n".join(f"- {k}: {v}" for k, v in integ.items()) + "\n")
    print("Integridade:", integ)
    df["orgao"] = df["orgaoJulgador"].apply(lambda v: " ".join(str((ler(v) or {}).get("nome", "")).split()).replace(" da comarca de", " da Comarca de"))
    df["classe_nome"] = df["classe"].apply(lambda v: (ler(v) or {}).get("nome", ""))
    df["assuntos_l"] = df["assuntos"].apply(lambda v: ler(v) or [])
    df = df[(df["grau"] == "G1") & df["orgao"].str.contains(r"Vara C[ií]vel", regex=True)]
    df = df[~df["orgao"].str.contains("Juizado|JESP|Fazenda|Sucess|Fam[ií]lia", regex=True)]
    n1 = len(df)
    df = df.drop_duplicates("numeroProcesso")
    df["ajuiz"] = df["dataAjuizamento"].apply(data)
    df["ano"] = df["ajuiz"].dt.year
    def achata(l):  # o DataJud às vezes traz assuntos aninhados: [[{...}], {...}]
        for a in (l if isinstance(l, list) else [l]):
            if isinstance(a, list): yield from achata(a)
            elif isinstance(a, dict): yield a
    df["assuntos_l"] = df["assuntos_l"].apply(lambda l: list(achata(l)))
    df["financ_estud"] = df["assuntos_l"].apply(lambda l: any(a.get("codigo") == 12925 for a in l))

    nomes = {}
    def primeira_sentenca(v):
        movs = ler(v) or []
        achou = []
        for m in movs:
            nm = norm(m.get("nome", ""))
            if SENTENCA.match(nm) and not NAO_SENTENCA.search(nm):
                achou.append((data(m.get("dataHora")), m.get("nome")))
        if not achou: return pd.NaT, None
        d, nm = min(achou, key=lambda x: x[0])
        nomes[nm] = nomes.get(nm, 0) + 1
        return d, nm

    res = df["movimentos"].apply(primeira_sentenca)
    df["sentenca"] = [r[0] for r in res]; df["tipo_sentenca"] = [r[1] for r in res]
    df["evento"] = df["sentenca"].notna().astype(int)
    df["sentenca"] = pd.to_datetime(df["sentenca"]); df["ajuiz"] = pd.to_datetime(df["ajuiz"])
    df["dias"] = (df["sentenca"].fillna(HOJE) - df["ajuiz"]).dt.days.astype(float)
    ruins = (df["dias"] < 0) | df["ajuiz"].isna() | (df["sentenca"] > HOJE)
    df = df[~ruins]

# ---- Outliers pela regra de Tukey (IQR), só para revisão: nada é removido ----
def tukey(serie, k=1.5):
    q1, q3 = serie.quantile([.25, .75]); iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr, iqr
enc = df[df.evento == 1]
if len(enc) >= 20:
    li, ls, iqr = tukey(enc["dias"])
    li3, ls3, _ = tukey(enc["dias"], 3)
    sus = enc[(enc.dias < li) | (enc.dias > ls)].assign(extremo=lambda t: (t.dias < li3) | (t.dias > ls3))
    sus[["numeroProcesso", "orgao", "ajuiz", "sentenca", "dias", "tipo_sentenca", "extremo"]] \
        .sort_values("dias", ascending=False).to_csv(f"{PASTA}/outliers_tempo_para_reler.csv", index=False)
    print(f"Outliers (Tukey) no tempo até a sentença: IQR = {iqr:.0f} dias; faixa {max(li,0):.0f} a {ls:.0f} dias; "
          f"{len(sus)} casos para reler ({int(sus.extremo.sum())} além de 3 x IQR). Nada foi removido.")

def resumo(g, rotulo):
    if len(g) < 5:
        return {"grupo": rotulo, "n": len(g), "com_sentenca": int(g.evento.sum())}, None
    km = KaplanMeierFitter().fit(g["dias"], g["evento"])
    from lifelines.utils import median_survival_times
    med = km.median_survival_time_
    ic = median_survival_times(km.confidence_interval_)
    p = {m: 1 - float(km.predict(m * 30.44)) for m in (6, 12, 24, 36)}
    return {"grupo": rotulo, "n": len(g), "com_sentenca": int(g.evento.sum()),
            "mediana_dias": med, "ic_inf": float(ic.iloc[0, 0]), "ic_sup": float(ic.iloc[0, 1]),
            **{f"p_{m}m": round(v, 3) for m, v in p.items()}}, km

# ---- Análise univariada (exploratória): números + gráficos de cada variável ----
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
enc = df[df.evento == 1]["dias"]
uni = {"n_total": len(df), "n_com_sentenca": len(enc), "n_abertos": int((df.evento == 0).sum()),
       "mediana_encerrados": enc.median(), "media_encerrados": round(enc.mean(), 1),
       "q1": enc.quantile(.25), "q3": enc.quantile(.75), "iqr": enc.quantile(.75) - enc.quantile(.25),
       "assimetria": round(enc.skew(), 2) if len(enc) > 2 else None}
pd.Series(uni).to_csv(f"{PASTA}/univariada_tempo.csv", header=["valor"])
for col in ("orgao", "tipo_sentenca", "classe_nome"):
    df[col].fillna("(sem sentença)" if col == "tipo_sentenca" else "(vazio)").value_counts() \
      .rename_axis(col).reset_index(name="n").assign(pct=lambda t: (100 * t.n / t.n.sum()).round(1)) \
      .to_csv(f"{PASTA}/univariada_{col}.csv", index=False)
if len(enc) >= 5:
    sns.set_theme(style="whitegrid", font_scale=.9)
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    sns.histplot(enc, bins=30, ax=ax[0, 0]); ax[0, 0].axvline(enc.median(), ls="--", color="#C0392B")
    ax[0, 0].set(title=f"Histograma: dias até a 1ª sentença (só encerrados, n={len(enc)})", xlabel="dias", ylabel="processos")
    sns.boxplot(y=enc, ax=ax[0, 1], width=.35)
    (sns.swarmplot if len(enc) <= 300 else sns.violinplot)(y=enc, ax=ax[0, 1], color="#3B6EA8", **({"size": 2.5} if len(enc) <= 300 else {"inner": None, "cut": 0, "alpha": .3}))
    ax[0, 1].set(title="Boxplot + " + ("swarm (cada ponto = 1 processo)" if len(enc) <= 300 else "violin"), ylabel="dias")
    ts = df["tipo_sentenca"].fillna("(sem sentença)")
    sns.countplot(y=ts, order=ts.value_counts().index, ax=ax[1, 0]); ax[1, 0].set(title="Tipo de 1ª sentença", xlabel="processos", ylabel="")
    top = df["orgao"].value_counts().head(15)
    sns.barplot(x=top.values, y=[o.replace(" da Comarca de Belo Horizonte", "") for o in top.index], ax=ax[1, 1])
    ax[1, 1].set(title="Processos por vara (15 maiores)", xlabel="processos", ylabel="")
    fig.suptitle("Análise univariada – TJMG, varas cíveis de BH", weight="bold"); fig.tight_layout()
    fig.savefig(f"{PASTA}/univariada.png", dpi=110); plt.close(fig)
print("Univariada:", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in uni.items()})
print("Aviso: a mediana dos encerrados subestima o tempo; a mediana correta é a do Kaplan-Meier, abaixo.")

linhas = [resumo(df, "Todos")[0]]
linhas.append(resumo(df[df.financ_estud], "Financiamento estudantil")[0])
linhas.append(resumo(df[~df.financ_estud], "Só cláusulas abusivas")[0])
for a, g in df.groupby("ano"): linhas.append(resumo(g, f"Ajuizados em {a}")[0])
tab = pd.DataFrame(linhas)
varas = []
for v, g in df.groupby("orgao"):
    if len(g) >= 30: r = resumo(g, v)[0]; varas.append(r)
varas = pd.DataFrame(varas).sort_values("mediana_dias") if varas else pd.DataFrame()

pd.set_option("display.width", 200, "display.max_columns", 20)
print(f"coletados {n0} -> varas cíveis G1 {n1} -> analisados {len(df)} (datas inválidas removidas: {int(ruins.sum())})")
print(tab.to_string(index=False)); print(varas.to_string(index=False))
print("tipos de 1ª sentença:", sorted(nomes.items(), key=lambda x: -x[1])[:15])
tab.to_csv(f"{PASTA}/resultado_geral.csv", index=False); varas.to_csv(f"{PASTA}/resultado_varas.csv", index=False)
df.drop(columns=["movimentos", "assuntos_l"]).to_csv(f"{PASTA}/base_analise.csv", index=False)

# ---- Análise bivariada: tempo × vara, tempo × assunto, sentença × assunto ----
from lifelines.statistics import multivariate_logrank_test, logrank_test
from scipy.stats import kruskal, chi2_contingency
biv = []
grandes = df["orgao"].value_counts()[lambda s: s >= 30].index
dv = df[df["orgao"].isin(grandes)]
if len(grandes) >= 2:
    t = multivariate_logrank_test(dv["dias"], dv["orgao"], dv["evento"])
    biv.append(("Tempo até a sentença × vara (varas com n ≥ 30)", "log-rank (com abertos)", round(t.p_value, 4), len(grandes)))
    encv = dv[dv.evento == 1]
    if encv["orgao"].nunique() >= 2:
        h = kruskal(*[g["dias"].values for _, g in encv.groupby("orgao")])
        biv.append(("Tempo × vara (só encerrados, descritivo)", "Kruskal-Wallis", round(h.pvalue, 4), encv["orgao"].nunique()))
    sns.set_theme(style="whitegrid", font_scale=.9)
    ordem = encv.groupby("orgao")["dias"].median().sort_values().index
    nomes = {o: o.replace(" da Comarca de Belo Horizonte", "") for o in ordem}
    fig, ax = plt.subplots(figsize=(12, max(4, .45 * len(ordem) + 1.5)))
    sns.boxplot(x="dias", y="orgao", data=encv, order=ordem, ax=ax, color="#A9C4E3", showfliers=False)
    # swarm por cima: cada ponto = 1 processo (mostra o n real e os outliers); com grupos grandes, strip
    pontos = sns.swarmplot if encv["orgao"].value_counts().max() <= 300 else sns.stripplot
    pontos(x="dias", y="orgao", data=encv, order=ordem, ax=ax, color="#1F3B5C", size=3.5, alpha=.7)
    ax.set_yticks(range(len(ordem)), [f"{nomes[o]} (n={int((encv.orgao == o).sum())})" for o in ordem])
    ax.set(title="Tempo até a 1ª sentença por vara – só encerrados (a resposta com abertos é o Kaplan-Meier)", xlabel="dias", ylabel="")
    fig.tight_layout(); fig.savefig(f"{PASTA}/bivariada_tempo_vara.png", dpi=110); plt.close(fig)
fe, ca = df[df.financ_estud], df[~df.financ_estud]
if len(fe) >= 5 and len(ca) >= 5:
    t = logrank_test(fe["dias"], ca["dias"], fe["evento"], ca["evento"])
    biv.append(("Tempo × assunto (financ. estudantil × demais)", "log-rank (com abertos)", round(t.p_value, 4), 2))
    ct = pd.crosstab(df["financ_estud"].map({True: "Financ. estudantil", False: "Cláusulas abusivas (demais)"}),
                     df["tipo_sentenca"].fillna("(sem sentença)"))
    (ct.div(ct.sum(1), axis=0) * 100).round(1).to_csv(f"{PASTA}/bivariada_sentenca_x_assunto_pct_linha.csv")
    ct.to_csv(f"{PASTA}/bivariada_sentenca_x_assunto_n.csv")
    if ct.shape[1] >= 2:
        chi = chi2_contingency(ct)
        biv.append(("Tipo de 1ª sentença × assunto", "qui-quadrado", round(chi.pvalue, 4), int(ct.values.sum())))
# ---- Histogramas sobrepostos (numérica × categórica): forma da distribuição por grupo ----
# Só encerrados (descritivo); densidade por grupo para não favorecer o grupo maior. Grupos com n < 30 ficam fora.
paineis = []
ts = df.loc[df.evento == 1, "tipo_sentenca"]
top = ts.value_counts()[lambda s: s >= 30].index[:3]
if len(top) >= 2:
    paineis.append(("Tipo da 1ª sentença", df[(df.evento == 1) & df.tipo_sentenca.isin(top)].assign(grupo=lambda d: d.tipo_sentenca)))
ass = df[df.evento == 1].assign(grupo=lambda d: d.financ_estud.map({True: "Financ. estudantil", False: "Demais (cláusulas abusivas)"}))
if ass["grupo"].value_counts().min() >= 30 and ass["grupo"].nunique() == 2:
    paineis.append(("Assunto", ass))
if paineis:
    fig, axs = plt.subplots(len(paineis), 1, figsize=(11, 4 * len(paineis)), squeeze=False)
    for a, (tit, d) in zip(axs[:, 0], paineis):
        ns = d["grupo"].value_counts()
        d = d.assign(grupo=d["grupo"].map(lambda g: f"{g} (n={ns[g]})"))
        sns.histplot(data=d, x="dias", hue="grupo", stat="density", common_norm=False, element="step",
                     fill=True, alpha=.25, bins=20, ax=a)
        for g, cor in zip(d["grupo"].unique(), sns.color_palette()):
            a.axvline(d.loc[d.grupo == g, "dias"].median(), ls="--", lw=1, color=cor)
        a.set(title=f"Tempo até a 1ª sentença por {tit.lower()} – só encerrados (tracejado = mediana)", xlabel="dias", ylabel="densidade")
    fig.tight_layout(); fig.savefig(f"{PASTA}/bivariada_histogramas.png", dpi=110); plt.close(fig)
else:
    print("Histogramas sobrepostos: nenhum par de grupos com n ≥ 30 encerrados.")

bivdf = pd.DataFrame(biv, columns=["comparação", "teste", "p", "grupos ou n"])
bivdf.to_csv(f"{PASTA}/bivariada_testes.csv", index=False)
print("\nBivariada (p < 0,05 indica associação; não indica causa):\n", bivdf.to_string(index=False))

# ---- Tempo do juiz: da conclusão ao próximo despacho, decisão ou sentença (dias corridos) ----
ATO_JUIZ = re.compile(r"(despacho|mero expediente|decis|liminar|tutela|saneamento|julgamento|procedencia|improcedencia|extincao|homologacao)")
def tempos_juiz(v):
    movs = sorted(ler(v) or [], key=lambda m: str(m.get("dataHora")))
    out = []
    for i, m in enumerate(movs):
        if norm(m.get("nome", "")).startswith("conclus"):
            for y in movs[i + 1:]:
                if norm(y.get("nome", "")).startswith("conclus"): break
                if ATO_JUIZ.search(norm(y.get("nome", ""))):
                    dd = (data(y.get("dataHora")) - data(m.get("dataHora"))).days
                    if dd >= 0: out.append((dd, y.get("nome")))
                    break
    return out
if USAR_BANCO:
    tj = con.execute("SELECT vara AS orgao, dias, ato, numero_cnj AS numeroProcesso FROM vw_tempo_juiz").df()
    tj = tj[tj["numeroProcesso"].isin(df["numeroProcesso"])].reset_index(drop=True)
else:
    base = pd.concat([pd.read_csv(a) for a in arqs], ignore_index=True)
    base = base[base["numeroProcesso"].isin(df["numeroProcesso"])].drop_duplicates("numeroProcesso")
    base["orgao"] = base["orgaoJulgador"].apply(lambda v: " ".join(str((ler(v) or {}).get("nome", "")).split()).replace(" da comarca de", " da Comarca de"))
    linhas_j = [(r.orgao, d, nm, r.numeroProcesso) for r in base.itertuples() for d, nm in tempos_juiz(r.movimentos)]
    tj = pd.DataFrame(linhas_j, columns=["orgao", "dias", "ato", "numeroProcesso"])
if len(tj):
    tj["tipo"] = tj["ato"].map(lambda s: "sentença" if SENTENCA.match(norm(s)) else ("despacho" if "despacho" in norm(s) or "expediente" in norm(s) else "decisão"))
    geral = tj.groupby("tipo")["dias"].describe(percentiles=[.25, .5, .75])[["count", "25%", "50%", "75%"]]
    print("\nTempo do juiz (conclusão -> ato), em dias corridos:\n", geral.to_string())
    porv = tj.groupby("orgao")["dias"].agg(n="count", mediana="median", p75=lambda s: s.quantile(.75))
    porv = porv[porv.n >= 30].sort_values("mediana")
    print(porv.to_string()); geral.to_csv(f"{PASTA}/tempo_juiz_geral.csv"); porv.to_csv(f"{PASTA}/tempo_juiz_varas.csv")

# ---- Dispersão (numérica × numérica) no nível da vara: tempo do juiz × tempo até a sentença ----
from scipy.stats import spearmanr
if len(tj):
    jv = tj.groupby("orgao")["dias"].agg(n_atos="count", juiz_mediana="median")
    sv = df.groupby("orgao").agg(n_proc=("dias", "size"), sent_mediana=("dias", lambda s: s[df.loc[s.index, "evento"] == 1].median()))
    vv = jv.join(sv, how="inner").query("n_atos >= 30 and n_proc >= 10").dropna()
    if len(vv) >= 8:
        rho, p = spearmanr(vv["juiz_mediana"], vv["sent_mediana"])
        vv.to_csv(f"{PASTA}/dispersao_varas.csv")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(vv["juiz_mediana"], vv["sent_mediana"], s=vv["n_proc"] * 3, alpha=.5, color="#3B6EA8")
        for o, r in vv.iterrows():
            ax.annotate(o.split(" Vara")[0], (r.juiz_mediana, r.sent_mediana), fontsize=7, xytext=(3, 3), textcoords="offset points")
        ax.set(title=f"Por vara: tempo do juiz × tempo até a sentença (n={len(vv)} varas)\nSpearman = {rho:.2f} (p = {p:.3f}); tamanho do ponto = nº de processos",
               xlabel="mediana do tempo do juiz, da conclusão ao ato (dias)", ylabel="mediana até a 1ª sentença, só encerrados (dias)")
        fig.tight_layout(); fig.savefig(f"{PASTA}/dispersao_varas.png", dpi=110); plt.close(fig)
        print(f"\nDispersão por vara: Spearman = {rho:.2f} (p = {p:.3f}), {len(vv)} varas. "
              "Associação no nível da vara não vale para cada processo (falácia ecológica).")

# ---- Mapa de calor 1: vara × tipo da 1ª sentença (categórica × categórica), % na linha ----
GRUPO_SENT = {"procedencia em parte": "Proc. em parte", "procedencia": "Procedência", "improcedencia": "Improcedência",
              "homologacao": "Acordo", "desistencia": "Extinção s/ mérito", "indeferimento": "Extinção s/ mérito"}
def grupo_sent(s):
    if pd.isna(s): return None
    n = norm(s)
    if n.startswith("improcedencia do pedido e"): return "Outros"
    for k, v in GRUPO_SENT.items():
        if n.startswith(k): return v
    return "Outros"
df["grupo_sent"] = df["tipo_sentenca"].map(grupo_sent)
sen = df[df.evento == 1]
nv = sen["orgao"].value_counts()
hv = sen[sen["orgao"].isin(nv[nv >= 10].index)]          # 10–29: exploratório, marcado com *
if hv["orgao"].nunique() >= 3:
    cols = [c for c in ["Procedência", "Proc. em parte", "Improcedência", "Acordo", "Extinção s/ mérito", "Outros"] if c in set(hv.grupo_sent)]
    ct = pd.crosstab(hv["orgao"], hv["grupo_sent"])[cols]
    pct = ct.div(ct.sum(1), axis=0) * 100
    pct = pct.sort_values("Improcedência" if "Improcedência" in pct else cols[0])
    ct = ct.loc[pct.index]
    rot = [f"{o.split(' da Comarca')[0]} (n={int(ct.loc[o].sum())}){'' if ct.loc[o].sum() >= 30 else ' *'}" for o in pct.index]
    chi = chi2_contingency(ct)
    baixa = (chi.expected_freq < 5).mean()
    fig, ax = plt.subplots(figsize=(10, max(4, .33 * len(pct) + 2)))
    sns.heatmap(pct, annot=True, fmt=".0f", cmap="Blues", vmin=0, vmax=100, cbar_kws={"label": "% das sentenças da vara"},
                yticklabels=rot, linewidths=.5, ax=ax)
    ax.set(title=f"Vara × tipo da 1ª sentença (% na linha; ordenado por improcedência)\n"
                 f"qui-quadrado p = {chi.pvalue:.3f}; {baixa:.0%} das células com esperado < 5" + "; * = n < 30, exploratório",
           xlabel="", ylabel="")
    fig.tight_layout(); fig.savefig(f"{PASTA}/mapa_calor_vara_sentenca.png", dpi=110); plt.close(fig)
    pct.round(1).assign(n=ct.sum(1)).to_csv(f"{PASTA}/mapa_calor_vara_sentenca.csv")
    print(f"\nMapa de calor vara × sentença: {len(pct)} varas, qui-quadrado p = {chi.pvalue:.4f} "
          f"({baixa:.0%} das células com esperado < 5: leia o p com cautela). Vara diferente ≠ juiz diferente: confira o tipo de caso.")

# ---- Mapa de calor 2: matriz de correlação (Spearman) entre indicadores de cada vara ----
if len(tj):
    ind = df.groupby("orgao").agg(
        n_proc=("dias", "size"),
        pct_encerrados=("evento", lambda s: 100 * s.mean()),
        sent_mediana=("dias", lambda s: s[df.loc[s.index, "evento"] == 1].median()),
        pct_acordo=("grupo_sent", lambda s: 100 * (s == "Acordo").sum() / max(s.notna().sum(), 1)),
        pct_improc=("grupo_sent", lambda s: 100 * (s == "Improcedência").sum() / max(s.notna().sum(), 1)),
        pct_proced=("grupo_sent", lambda s: 100 * s.isin(["Procedência", "Proc. em parte"]).sum() / max(s.notna().sum(), 1)))
    ind = jv.join(ind, how="inner").query("n_atos >= 30 and n_proc >= 10").drop(columns="n_atos").dropna()
    if len(ind) >= 8:
        nomes_ind = {"juiz_mediana": "Tempo do juiz", "sent_mediana": "Tempo até sentença", "pct_encerrados": "% encerrados",
                     "pct_acordo": "% acordo", "pct_improc": "% improcedência", "pct_proced": "% procedência (total+parcial)",
                     "n_proc": "Nº de processos"}
        ind = ind[list(nomes_ind)].rename(columns=nomes_ind)
        rho, pv = spearmanr(ind)
        rho = pd.DataFrame(rho, index=ind.columns, columns=ind.columns)
        pv = pd.DataFrame(pv, index=ind.columns, columns=ind.columns)
        txt = rho.round(2).astype(str) + pv.map(lambda p: "*" if p < .05 else "")
        mask = np.triu(np.ones_like(rho, dtype=bool))
        fig, ax = plt.subplots(figsize=(9, 7))
        sns.heatmap(rho, mask=mask, annot=txt, fmt="", cmap="vlag", vmin=-1, vmax=1, center=0, linewidths=.5,
                    cbar_kws={"label": "Spearman ρ"}, ax=ax)
        ax.set(title=f"Correlação entre indicadores das varas (n={len(ind)} varas; * = p < 0,05)\n"
                     "Nível da vara (falácia ecológica); % procedência e % improcedência se excluem (relação circular)")
        fig.tight_layout(); fig.savefig(f"{PASTA}/mapa_calor_correlacao_varas.png", dpi=110); plt.close(fig)
        rho.round(3).to_csv(f"{PASTA}/correlacao_varas_rho.csv"); pv.round(4).to_csv(f"{PASTA}/correlacao_varas_p.csv")
        print(f"Matriz de correlação por vara: {len(ind)} varas (ver mapa_calor_correlacao_varas.png).")

# ---- Análise multivariada: regressão de Cox (tempo até a 1ª sentença, com abertos) ----
# Pergunta: a vara continua associada ao tempo depois de controlar ano de ajuizamento, classe e assunto?
# HR > 1 = sentencia mais depressa que a vara de referência; HR < 1 = mais devagar (mesmo ano, classe e assunto).
from lifelines import CoxPHFitter
from lifelines.statistics import proportional_hazard_test
cx = df[["dias", "evento", "orgao", "ano", "classe_nome", "financ_estud"]].copy()
cx = cx[cx.dias > 0]
nproc = cx["orgao"].value_counts()
cx["vara"] = cx["orgao"].where(cx["orgao"].map(nproc) >= 10, "Outras varas (n<10)").str.replace(" da Comarca de Belo Horizonte", "")
cx["classe"] = cx["classe_nome"].where(cx["classe_nome"].isin(["Procedimento Comum Cível", "Cumprimento de sentença"]), "Outras classes")
ref = cx["vara"].value_counts().index[0]                       # referência: a vara com mais processos
covs = ["vara", "ano"] + (["financ_estud"] if cx.loc[cx.financ_estud, "evento"].sum() >= 10 else [])
X = pd.get_dummies(cx[covs].astype(str), drop_first=False, dtype=float)
X = X.drop(columns=[f"vara_{ref}", f"ano_{cx['ano'].min()}"]
           + ([c for c in X if c.startswith("financ_estud_False")]), errors="ignore")
X = X.loc[:, X.sum() >= 5]
X[["dias", "evento", "classe"]] = cx[["dias", "evento", "classe"]]
epv = cx["evento"].sum() / (X.shape[1] - 3)
if epv >= 5 and cx["evento"].sum() >= 50:
    # classe entra como estrato (curva-base própria), porque viola a proporcionalidade
    cph = CoxPHFitter(penalizer=0.01).fit(X, "dias", "evento", strata=["classe"])
    s = cph.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]]
    s.columns = ["HR", "IC95_inf", "IC95_sup", "p"]
    from statsmodels.stats.multitest import multipletests
    iv = s.index.str.startswith("vara_")
    s.loc[iv, "p_holm"] = multipletests(s.loc[iv, "p"], method="holm")[1]   # 34 varas = 34 testes
    s.round(4).to_csv(f"{PASTA}/cox_resultados.csv")
    ph = proportional_hazard_test(cph, X, time_transform="rank").summary["p"]
    viol = ph[ph < .01]
    # Ranking bruto (mediana KM) × ajustado (HR do Cox), só varas no modelo
    hv = s[s.index.str.startswith("vara_")].rename(index=lambda i: i[5:]).sort_values("HR")
    fig, ax = plt.subplots(figsize=(9, max(4, .3 * len(hv) + 2)))
    cores = ["#B23A3A" if r.IC95_sup < 1 else ("#2E7D4F" if r.IC95_inf > 1 else "#7A7A7A") for r in hv.itertuples()]
    ax.errorbar(hv["HR"], range(len(hv)), xerr=[hv["HR"] - hv["IC95_inf"], hv["IC95_sup"] - hv["HR"]], fmt="none", ecolor=cores, lw=1.2)
    ax.scatter(hv["HR"], range(len(hv)), c=cores, zorder=3)
    ax.axvline(1, color="k", lw=.8, ls="--"); ax.set_xscale("log")
    ax.set_yticks(range(len(hv)), [f"{v} (n={int((cx.vara == v).sum())})" for v in hv.index])
    ax.set(title=f"Cox: velocidade até a 1ª sentença por vara, ajustada por ano e estratificada por classe\n"
                 f"ref. = {ref} | verde: mais rápida | vermelho: mais lenta | cinza: não demonstrado (IC 95% cruza 1)",
           xlabel="Hazard ratio (escala log)", ylabel="")
    fig.tight_layout(); fig.savefig(f"{PASTA}/cox_hr_varas.png", dpi=110); plt.close(fig)
    outros = s[~s.index.str.startswith("vara_")].round(3)
    print(f"\nCox (n = {len(cx)}, eventos = {int(cx.evento.sum())}, {X.shape[1]-3} parâmetros, {epv:.0f} eventos por parâmetro; "
          f"concordância = {cph.concordance_index_:.2f}). Referência: {ref}.")
    print("Controles (HR > 1 = mais rápido):\n", outros.to_string())
    print(f"Varas com HR demonstrado (IC não cruza 1): {int((hv.IC95_inf > 1).sum())} mais rápidas, {int((hv.IC95_sup < 1).sum())} mais lentas, de {len(hv)}; "
          f"após correção de Holm para {len(hv)} comparações: {int((hv.p_holm < .05).sum())}. "
          f"(Por acaso, esperam-se ~{.05*len(hv):.1f} varas com p < 0,05.)")
    ph.rename("p_schoenfeld").to_csv(f"{PASTA}/cox_proporcionalidade.csv")
    print("Proporcionalidade (Schoenfeld): " + ("ok, nenhuma variável com p < 0,01." if viol.empty else
          f"violada em {len(viol)} de {len(ph)} variáveis (ver cox_proporcionalidade.csv): nelas o HR é uma média no tempo "
          "(a vara pode ser rápida no início e lenta depois); leia junto com as curvas de Kaplan-Meier."))
    print("Ajuste só pelo que o DataJud mede: complexidade, partes e valor ficam fora (confusão residual). Associação, não causa.")
else:
    print(f"\nCox não ajustado: {epv:.1f} eventos por parâmetro (mínimo 5) ou menos de 50 sentenças.")

# ---- Dispersão multivariada ----
# (1) Varas: tempo do juiz × tempo até a sentença, com cor = 3ª variável e tamanho = nº de processos;
#     Spearman parcial = a relação depois de descontar a 3ª variável (correlação dos resíduos dos postos).
def spearman_parcial(d, x, y, z):
    r = d[[x, y, z]].rank()
    res = lambda a: r[a] - np.polyval(np.polyfit(r[z], r[a], 1), r[z])
    return spearmanr(res(x), res(y))
if len(tj) and "ind" in dir() and len(ind) >= 8:
    terceiras = ["% acordo", "% improcedência"]
    fig, axs = plt.subplots(1, 2, figsize=(14, 6))
    for a, z in zip(axs, terceiras):
        sc = a.scatter(ind["Tempo do juiz"], ind["Tempo até sentença"], c=ind[z], cmap="viridis",
                       s=ind["Nº de processos"] * 4, alpha=.75, edgecolors="k", linewidths=.4)
        for o, r in ind.iterrows():
            a.annotate(o.split(" Vara")[0], (r["Tempo do juiz"], r["Tempo até sentença"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
        fig.colorbar(sc, ax=a, label=z)
        rp, pp = spearman_parcial(ind, "Tempo do juiz", "Tempo até sentença", z)
        a.set(title=f"Cor = {z}\nSpearman parcial (descontando {z}) = {rp:.2f} (p = {pp:.3f})",
              xlabel="mediana do tempo do juiz (dias)", ylabel="mediana até a 1ª sentença, encerrados (dias)")
    rho0 = spearmanr(ind["Tempo do juiz"], ind["Tempo até sentença"])[0]
    fig.suptitle(f"Varas: tempo do juiz × tempo até a sentença (Spearman bruto = {rho0:.2f}); tamanho = nº de processos")
    fig.tight_layout(); fig.savefig(f"{PASTA}/dispersao_varas_3a_variavel.png", dpi=110); plt.close(fig)
    print(f"\nDispersão com 3ª variável: Spearman bruto {rho0:.2f}; parcial descontando "
          + "; ".join(f"{z}: {spearman_parcial(ind, 'Tempo do juiz', 'Tempo até sentença', z)[0]:.2f}" for z in terceiras)
          + ". Se o parcial cai muito, a 3ª variável explica parte da relação.")
    # (2) Matriz de dispersão (pairplot): todos os pares de indicadores das varas
    g = sns.pairplot(ind.rename(columns={"% procedência (total+parcial)": "% procedência", "Nº de processos": "Nº proc.",
                                         "Tempo até sentença": "Tempo sentença"}), corner=True, diag_kind="hist", plot_kws={"s": 25, "alpha": .7}, height=1.8)
    g.fig.suptitle(f"Matriz de dispersão dos indicadores das varas (n={len(ind)}; nível da vara)", y=1.01)
    g.savefig(f"{PASTA}/matriz_dispersao_varas.png", dpi=100); plt.close(g.fig)

# (3) Processos: tempo do juiz no processo × tempo até a sentença, um painel por classe, cor = ano
if len(tj):
    jp = tj.groupby("numeroProcesso")["dias"].median().rename("juiz_proc").reset_index()
    pp = df[df.evento == 1].merge(jp, on="numeroProcesso")
    pp["juiz_log"] = pp["juiz_proc"] + 1                     # +1 para caber o zero na escala log
    pp["classe"] = pp["classe_nome"].where(pp["classe_nome"].isin(["Procedimento Comum Cível", "Cumprimento de sentença"]), "Outras classes")
    cls = pp["classe"].value_counts()[lambda s: s >= 30].index.tolist()
    pp = pp[pp.classe.isin(cls)]
    if len(cls):
        g = sns.FacetGrid(pp, col="classe", col_order=cls, hue="ano", height=4.5, aspect=1.1, sharex=True, sharey=True)
        g.map_dataframe(sns.scatterplot, x="juiz_log", y="dias", alpha=.5, s=18).add_legend(title="ano de ajuizamento")
        for a, c in zip(g.axes.flat, cls):
            d = pp[pp.classe == c]
            r, p = spearmanr(d["juiz_proc"], d["dias"])
            a.set_title(f"{c} (n={len(d)})\nSpearman = {r:.2f} (p = {p:.3f})")
            a.set_xscale("log")
        g.set_axis_labels("tempo do juiz no processo (mediana, dias + 1, log)", "dias até a 1ª sentença")
        g.fig.suptitle("Processo a processo, por classe (só encerrados). O tempo do juiz é parte do tempo total: relação em parte circular", y=1.1)
        g.savefig(f"{PASTA}/dispersao_processos_por_classe.png", dpi=100); plt.close(g.fig)
        print("Dispersão por processo e classe: " + "; ".join(
            f"{c}: ρ = {spearmanr(pp.loc[pp.classe == c, 'juiz_proc'], pp.loc[pp.classe == c, 'dias'])[0]:.2f} (n = {(pp.classe == c).sum()})" for c in cls))

# ---- Grupo identificado pelo DJEN (credores do estudo) × demais processos ----
if USAR_BANCO:
    try:
        cr = con.execute("SELECT dias, evento, credores, achado_pelo_datajud FROM vw_tempo_sentenca WHERE credores IS NOT NULL").df()
        if len(cr):
            print(f"\nProcessos dos credores do estudo (DJEN): {len(cr)}, {int(cr.evento.sum())} com sentença; "
                  f"{int((~cr.achado_pelo_datajud).sum())} não seriam achados pelos filtros do DataJud.")
            for c, g in cr.assign(c=cr.credores.str.split('; ')).explode('c').groupby('c'):
                print(f"  {c}: {len(g)} processos, {int(g.evento.sum())} sentenças" + (
                      f"; mediana KM {KaplanMeierFitter().fit(g.dias, g.evento).median_survival_time_:.0f} dias" if len(g) >= 30 else
                      " (menos de 30: só contagem)"))
    except Exception as e:
        print("Grupo dos credores não calculado:", e)

# ---- Modelo preditivo (Cox com fases variáveis no tempo), só quando a fonte é o banco ----
if USAR_BANCO:
    try:
        import modelo_tempo
        con.close()
        modelo_tempo.rodar(PASTA)
        print("Previsão para um processo:  py prever.py <numero_cnj>")
    except Exception as e:
        print("Modelo preditivo não rodou:", e)

