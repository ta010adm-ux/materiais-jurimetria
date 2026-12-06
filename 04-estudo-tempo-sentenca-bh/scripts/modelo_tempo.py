# Modelo preditivo do tempo até a 1ª sentença (varas cíveis de BH), lido do banco jurimetria.duckdb.
# Regressão de Cox com covariáveis que mudam no tempo (fase do processo), validada em processos separados.
# Uso direto:  py modelo_tempo.py [pasta]          -> treina, valida e salva o relatório
#              py prever.py <numero_cnj> [pasta]    -> previsão para um processo
import json, os, pickle, sys, warnings
warnings.filterwarnings("ignore")                # avisos de convergência do lifelines (o relatório traz a validação)
import duckdb, numpy as np, pandas as pd
from lifelines import CoxTimeVaryingFitter, KaplanMeierFitter
from lifelines.utils import concordance_index

SEMENTE = 42
HORIZONTES = (180, 365, 730)              # previsões: sentença em até 6, 12 e 24 meses a partir de hoje
MARCOS = (180, 365, 540)                  # dias desde o ajuizamento em que a validação "congela" o processo

# Fases, por código de movimento (TPU). Cada uma vira 1 a partir da data em que ocorreu pela primeira vez.
FASES = {
    "conciliacao":  "codigo IN (12624, 12740)",                    # audiência do art. 334 / de conciliação
    "saneado":      "codigo = 12387",                              # decisão de saneamento e organização
    "aij":          "codigo = 12750",                              # audiência de instrução e julgamento
    "tutela":       "codigo IN (785, 792)",                        # antecipação de tutela / liminar
}
SUSPENDE, RETOMA = 12065, 12066                                    # suspensão/sobrestamento e levantamento

def carregar(banco):
    con = duckdb.connect(banco, read_only=True)
    base = con.execute("SELECT id_datajud, numero_cnj, vara, classe, data_ajuizamento, dias, evento "
                       "FROM vw_tempo_sentenca WHERE dias > 0 ORDER BY id_datajud").df()
    ids = tuple(base["id_datajud"])
    marcos = {}
    for nome, cond in FASES.items():
        marcos[nome] = con.execute(f"SELECT id_datajud, min(data_hora) AS d FROM movimentos WHERE {cond} "
                                   "GROUP BY id_datajud").df()
    susp = con.execute(f"SELECT id_datajud, data_hora, codigo FROM movimentos WHERE codigo IN ({SUSPENDE}, {RETOMA}) "
                       "ORDER BY id_datajud, data_hora").df()
    con.close()
    for nome, m in marcos.items():
        base = base.merge(m.rename(columns={"d": f"d_{nome}"}), on="id_datajud", how="left")
        base[f"t_{nome}"] = (base[f"d_{nome}"] - base["data_ajuizamento"]).dt.days.clip(lower=0)
    susp = susp.merge(base[["id_datajud", "data_ajuizamento"]], on="id_datajud")
    susp["t"] = (susp["data_hora"] - susp["data_ajuizamento"]).dt.days.clip(lower=0)
    base["susp"] = base["id_datajud"].map(susp.groupby("id_datajud").apply(lambda g: list(zip(g.t, g.codigo == SUSPENDE))).to_dict())
    # Grupos estáveis: vara e classe com poucos processos viram "Outras"
    nv = base["vara"].value_counts(); base["vara_g"] = base["vara"].where(base["vara"].map(nv) >= 30, "Outras varas")
    base["vara_g"] = base["vara_g"].str.replace(" da Comarca de Belo Horizonte", "", regex=False)
    base["classe_g"] = base["classe"].where(base["classe"].isin(["Procedimento Comum Cível", "Cumprimento de sentença"]), "Outras classes")
    return base

def estado(r, t):
    """Covariáveis de fase de um processo no dia t (0/1), usando só o que ocorreu até t."""
    x = {n: int(pd.notna(r[f"t_{n}"]) and r[f"t_{n}"] <= t) for n in FASES}
    s = 0
    for tt, on in (r["susp"] if isinstance(r["susp"], list) else []):
        if tt <= t: s = int(on)
    x["suspenso"] = s
    return x

def longo(base):
    """Formato longo (início, fim] por processo, quebrando nos dias em que a fase muda."""
    linhas = []
    for r in base.itertuples(index=False):
        r = r._asdict()
        cortes = {0, r["dias"]}
        cortes |= {int(r[f"t_{n}"]) for n in FASES if pd.notna(r[f"t_{n}"]) and 0 < r[f"t_{n}"] < r["dias"]}
        cortes |= {int(t) for t, _ in (r["susp"] if isinstance(r["susp"], list) else []) if 0 < t < r["dias"]}
        cortes = sorted(cortes)
        for a, b in zip(cortes[:-1], cortes[1:]):
            linhas.append({"id": r["id_datajud"], "inicio": a, "fim": b, "evento": int(r["evento"] and b == r["dias"]),
                           "vara_g": r["vara_g"], "classe_g": r["classe_g"], **estado(r, a)})
    return pd.DataFrame(linhas)

def matriz(d, colunas=None):
    X = pd.get_dummies(d, columns=["vara_g", "classe_g"], dtype=float)
    ref = ["vara_g_2ª Vara Cível", "classe_g_Procedimento Comum Cível"]   # referências
    X = X.drop(columns=[c for c in ref if c in X])
    if colunas is not None:
        for c in colunas:
            if c not in X: X[c] = 0.0
        X = X[["id", "inicio", "fim", "evento"] + [c for c in colunas]]
    return X

def treinar(base):
    L = longo(base)
    X = matriz(L)
    cov = [c for c in X if c not in ("id", "inicio", "fim", "evento") and X[c].sum() >= 20]
    X = X[["id", "inicio", "fim", "evento"] + cov]
    m = CoxTimeVaryingFitter(penalizer=0.05).fit(X, id_col="id", start_col="inicio", stop_col="fim", event_col="evento")
    return m, cov

def risco(m, cov, r, t):
    x = {**estado(r, t), **{c: 0.0 for c in cov if c.startswith(("vara_g_", "classe_g_"))}}
    for c in (f"vara_g_{r['vara_g']}", f"classe_g_{r['classe_g']}"):
        if c in x: x[c] = 1.0
    linha = pd.DataFrame([{c: float(x.get(c, 0.0)) for c in cov}])
    return float(np.asarray(m.predict_partial_hazard(linha)).ravel()[0])   # mesma escala do risco-base

def H0(m, t):
    h = m.baseline_cumulative_hazard_.iloc[:, 0]
    return float(h[h.index <= t].iloc[-1]) if (h.index <= t).any() else 0.0

def prob_sentenca(m, cov, r, t_atual, horizonte):
    """P(sentença em até `horizonte` dias | sem sentença no dia t_atual e fase atual mantida)."""
    hr = risco(m, cov, r, t_atual)
    return 1 - np.exp(-(H0(m, t_atual + horizonte) - H0(m, t_atual)) * hr)

def mediana_restante(m, cov, r, t_atual, teto=3650):
    hr = risco(m, cov, r, t_atual); h0 = H0(m, t_atual)
    for d in range(1, teto):
        if 1 - np.exp(-(H0(m, t_atual + d) - h0) * hr) >= .5: return d
    return None

def validar(base, m, cov, teste):
    """Em cada marco, congela os processos de teste ainda sem sentença e compara previsão × o que aconteceu."""
    res, calib = [], []
    for Lm in MARCOS:
        q = teste[teste["dias"] > Lm]
        if len(q) < 50: continue
        p = np.array([prob_sentenca(m, cov, r, Lm, 365) for _, r in q.iterrows()])
        rest, ev = (q["dias"] - Lm).values, q["evento"].values
        c = concordance_index(rest, -p, ev)
        # linha de base: Kaplan-Meier sem covariáveis, igual para todos (C = 0,5 por definição)
        km = KaplanMeierFitter().fit(rest, ev); base_p = 1 - float(km.predict(365))
        q = q.assign(p=p, rest=rest)
        q["faixa"] = pd.qcut(q["p"], 4, labels=["1 (menor)", "2", "3", "4 (maior)"], duplicates="drop")
        for f, g in q.groupby("faixa", observed=True):
            obs = 1 - float(KaplanMeierFitter().fit(g["rest"], g["evento"]).predict(365))
            calib.append({"marco_dias": Lm, "faixa_prevista": f, "n": len(g), "prevista": round(g["p"].mean(), 3), "observada": round(obs, 3)})
        res.append({"marco_dias": Lm, "n_teste": len(q), "C_index": round(c, 3), "taxa_base_12m": round(base_p, 3)})
    return pd.DataFrame(res), pd.DataFrame(calib)

def rodar(pasta):
    banco = f"{pasta}/jurimetria.duckdb"
    base = carregar(banco)
    rng = np.random.default_rng(SEMENTE)
    teste_ids = set(rng.choice(np.sort(base["id_datajud"].unique()), size=len(base) // 4, replace=False))
    treino, teste = base[~base.id_datajud.isin(teste_ids)], base[base.id_datajud.isin(teste_ids)]
    m, cov = treinar(treino)
    val, cal = validar(base, m, cov, teste)
    # Modelo final com todos os dados (a validação acima mede o desempenho esperado dele)
    mf, covf = treinar(base)
    coef = mf.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]].round(4)
    coef.columns = ["HR", "IC95_inf", "IC95_sup", "p"]
    coef.to_csv(f"{pasta}/modelo_coeficientes.csv"); val.to_csv(f"{pasta}/modelo_validacao.csv", index=False)
    cal.to_csv(f"{pasta}/modelo_calibracao.csv", index=False)
    with open(f"{pasta}/modelo_tempo.pkl", "wb") as f: pickle.dump({"modelo": mf, "cov": covf}, f)
    print(f"\nModelo preditivo (Cox com fases variáveis no tempo): {len(base)} processos, {int(base.evento.sum())} sentenças; "
          f"treino {len(treino)}, teste {len(teste)} (semente {SEMENTE}).")
    print("Validação no teste (C-index: 0,5 = acaso; previsão de sentença em 12 meses a partir do marco):")
    print(val.to_string(index=False))
    print("Calibração (prevista × observada, por quartil de risco):"); print(cal.to_string(index=False))
    print("Efeitos (HR > 1 = sentença mais cedo, mantido o resto):")
    print(coef[~coef.index.str.startswith("vara_g_")].to_string())
    return mf, covf, base

if __name__ == "__main__":
    rodar(sys.argv[1] if len(sys.argv) > 1 else "dados/estudo_bh")
