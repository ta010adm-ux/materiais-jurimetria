# Coleta no DataJud (CNJ), para qualquer estudo descrito num estudo.json.
#   py coletar_datajud.py estudos/<estudo>.json            -> DESCOBRIR: processos pelos filtros (grau, município, assunto, classe, órgão, período)
#   py coletar_datajud.py estudos/<estudo>.json --numeros  -> COMPLETAR: busca pelo número os processos que só o DJEN achou
# Saída: <pasta>/<prefixo>_AAAA_MM.csv (pelos filtros) e <pasta>/<prefixo>_por_numero.csv (pelo número).
# Retoma de onde parou (estado em <pasta>/parcial/). Pode interromper com Ctrl+C.
import datetime as dt, json, sys, time
import pandas as pd, requests
import juscraper as jus
from comum import (carregar_estudo, Log, pedir, le_json, anexa_jsonl, le_jsonl, so_digitos,
                   Indisponivel, Definitivo, Lento)

if len(sys.argv) < 2: sys.exit(__doc__ or "Uso: py coletar_datajud.py estudos/<estudo>.json [--numeros]")
E = carregar_estudo(sys.argv[1]); P = E["_pasta"]; PRE = E["prefixo"]; CFG = E["datajud"]
log = Log(P, "datajud")
PAGINA_IDS, LOTE, LOTE_MIN, PAUSA = 1000, 50, 5, 2
dj = jus.scraper("datajud")
URL = f"{dj.BASE_API_URL}/api_publica_{E['tribunal'].lower()}/_search"
sessao = requests.Session()
sessao.headers.update({"Authorization": f"APIKey {dj.api_key}", "Content-Type": "application/json"})
post = lambda corpo, rotulo, **kw: pedir(sessao, "POST", URL, log, rotulo, json=corpo, **kw)
COLS_JSON = ("movimentos", "assuntos", "orgaoJulgador", "classe", "sistema", "formato")

def filtro(ini, fim):
    """Filtros do estudo. Data de ajuizamento nos dois formatos do DataJud (AAAAMMDDhhmmss e ISO)."""
    f = []
    if CFG.get("graus"): f.append({"bool": {"should": [{"match": {"grau": g}} for g in CFG["graus"]], "minimum_should_match": 1}})
    if CFG.get("assuntos"): f.append({"terms": {"assuntos.codigo": CFG["assuntos"]}})
    if CFG.get("classes"): f.append({"terms": {"classe.codigo": CFG["classes"]}})
    if CFG.get("municipios_ibge"): f.append({"terms": {"orgaoJulgador.codigoMunicipioIBGE": CFG["municipios_ibge"]}})
    if CFG.get("orgaos"): f.append({"terms": {"orgaoJulgador.codigo": CFG["orgaos"]}})
    f.append({"bool": {"should": [
        {"range": {"dataAjuizamento": {"gte": ini.strftime("%Y%m%d") + "000000", "lte": fim.strftime("%Y%m%d") + "235959"}}},
        {"range": {"dataAjuizamento": {"gte": ini.isoformat(), "lte": fim.isoformat() + "T23:59:59"}}}],
        "minimum_should_match": 1}})
    return {"bool": {"filter": f}}

def salvar_csv(docs, arq):
    df = pd.DataFrame(docs) if docs else pd.DataFrame(columns=["numeroProcesso"])
    if "id" in df: df = df.drop_duplicates(subset="id")
    for c in COLS_JSON:
        if c in df: df[c] = df[c].apply(lambda v: json.dumps(v, ensure_ascii=False, default=str))
    df.to_csv(arq, index=False, encoding="utf-8-sig")
    return len(df)

def baixar_por_id(ids, arq_det, rotulo):
    """Baixa os processos completos pelo identificador, em lotes; retoma pelo que já está no jsonl."""
    feitos = {d["id"] for d in le_jsonl(arq_det)}
    faltam, lote, n = [i for i in ids if i not in feitos], LOTE, 0
    while faltam:
        n += 1; parte = faltam[:lote]
        try:
            resp = post({"query": {"terms": {"id.keyword": parte}}, "size": len(parte), "_source": True},
                        f"{rotulo} lote {n} ({len(feitos)}/{len(ids)})", avisa_lento=True)
        except Lento as e:
            lote = max(lote // 2, LOTE_MIN); log(f"{rotulo}: {e}; lote reduzido para {lote}."); time.sleep(60 if lote == LOTE_MIN else 0); continue
        docs = [h["_source"] for h in resp.get("hits", {}).get("hits", [])]
        anexa_jsonl(arq_det, docs)
        feitos |= {d.get("id") for d in docs} | set(parte)          # os que não voltaram não são pedidos de novo
        faltam = [i for i in faltam if i not in feitos]
        if n % 5 == 0: log(f"{rotulo}: {len(feitos)} de {len(ids)}")
        time.sleep(PAUSA)

def descobrir():
    ini0 = dt.date.fromisoformat(E["periodo"][0]); fim0 = dt.date.fromisoformat(E["periodo"][1])
    meses = pd.period_range(ini0.strftime("%Y-%m"), fim0.strftime("%Y-%m"), freq="M")
    faltam = [p for p in meses if not (P / f"{PRE}_{p.year}_{p.month:02d}.csv").exists()]
    log(f"DataJud ({E['tribunal']}): descoberta pelos filtros; {len(meses)} meses, faltam {len(faltam)}.")
    for ano in sorted({p.year for p in faltam}):
        arq_ids = P / "parcial" / f"{PRE}_ids_{ano}.json"
        st = le_json(arq_ids, None)
        if not (st and st.get("completo")):
            q = filtro(max(ini0, dt.date(ano, 1, 1)), min(fim0, dt.date(ano, 12, 31)))
            ids, depois, total, pag = [], None, None, 0
            while True:
                pag += 1
                corpo = {"query": q, "size": PAGINA_IDS, "_source": False, "track_total_hits": True, "sort": [{"id.keyword": "asc"}]}
                if depois: corpo["search_after"] = depois
                r = post(corpo, f"{ano} ids pág. {pag}")
                hits = r.get("hits", {}).get("hits", [])
                total = total if total is not None else int((r.get("hits", {}).get("total") or {}).get("value", 0))
                ids += [h["_id"] for h in hits]
                if len(hits) < PAGINA_IDS: break
                depois = hits[-1]["sort"]; time.sleep(PAUSA)
            st = {"completo": True, "total": total, "ids": sorted(set(ids))}
            arq_ids.write_text(json.dumps(st), "utf-8")
            log(f"{ano}: {len(st['ids'])} identificadores (CNJ informa {total}).")
        arq_det = P / "parcial" / f"{PRE}_det_{ano}.jsonl"
        baixar_por_id(st["ids"], arq_det, f"{ano} detalhes")
        docs = le_jsonl(arq_det)
        mes = lambda d: "".join(c for c in str(d.get("dataAjuizamento", "")) if c.isdigit())[:6]
        for p in [p for p in faltam if p.year == ano]:
            n = salvar_csv([d for d in docs if mes(d) == f"{p.year}{p.month:02d}"], P / f"{PRE}_{p.year}_{p.month:02d}.csv")
            log(f"{p}: {n} processos salvos.")
        arq_ids.unlink(missing_ok=True); arq_det.unlink(missing_ok=True)
    log("DataJud: descoberta concluída.")

def completar_numeros():
    """Processos que o DJEN descobriu e que não estão em nenhum CSV do DataJud: busca pelo número."""
    desc = P / "djen" / "descoberta.csv"
    if not desc.exists(): sys.exit("Sem descoberta do DJEN: rode antes  py coletar_djen.py " + sys.argv[1])
    d = pd.read_csv(desc, dtype=str)
    sel = (d["tribunal"] == E["tribunal"]) & (d["confere"] == "1")
    if "no_recorte" in d: sel &= d["no_recorte"] == "1"          # só o que está no universo do estudo
    alvo = set(d.loc[sel, "numero"].map(so_digitos))
    ja = set()
    for arq in P.glob(f"{PRE}_*.csv"):
        ja |= set(pd.read_csv(arq, dtype=str, usecols=["numeroProcesso"])["numeroProcesso"].map(so_digitos))
    feitos_arq = P / "parcial" / f"{PRE}_numeros_feitos.json"
    feitos = set(le_json(feitos_arq, []))
    faltam = sorted(alvo - ja - feitos)
    log(f"DataJud por número: {len(alvo)} descobertos pelo DJEN, {len(alvo & ja)} já no DataJud, {len(faltam)} a buscar.")
    arq_det = P / "parcial" / f"{PRE}_det_numeros.jsonl"
    for i in range(0, len(faltam), 20):
        parte = faltam[i:i + 20]
        q = {"bool": {"should": [{"match": {"numeroProcesso": n}} for n in parte], "minimum_should_match": 1}}
        r = post({"query": q, "size": 200, "_source": True}, f"números {i + 1}-{i + len(parte)} de {len(faltam)}")
        anexa_jsonl(arq_det, [h["_source"] for h in r.get("hits", {}).get("hits", [])])
        feitos |= set(parte); feitos_arq.write_text(json.dumps(sorted(feitos)), "utf-8"); time.sleep(PAUSA)
    docs = le_jsonl(arq_det)
    n = salvar_csv(docs, P / f"{PRE}_por_numero.csv")
    achados = {so_digitos(x.get("numeroProcesso")) for x in docs}
    nao = sorted((alvo - ja) - achados)
    (P / "djen" / "nao_achados_no_datajud.txt").write_text("\n".join(nao), "utf-8")
    log(f"DataJud por número: {n} registros salvos; {len(nao)} números sem registro no DataJud (sigilo, atraso ou fora do índice).")

try:
    completar_numeros() if "--numeros" in sys.argv else descobrir()
except Indisponivel as e: log(f"Encerrado: servidor indisponível ({e}). Progresso salvo; rode de novo mais tarde."); sys.exit(1)
except Definitivo as e: log(f"Encerrado por erro que repetir não resolve: {e}"); sys.exit(2)
except KeyboardInterrupt: log("Interrompido pelo usuário. Progresso salvo."); sys.exit(130)
