# Coleta no DJEN (Diário de Justiça Eletrônico Nacional, API pública de comunicações do CNJ).
#   py coletar_djen.py estudos/<estudo>.json              -> DESCOBRIR: processos por parte (credor), termo do texto ou OAB
#   py coletar_djen.py estudos/<estudo>.json --completar  -> COMPLETAR: todas as intimações dos processos do universo
# Saída em <pasta>/djen/: comunicacoes.jsonl (texto, partes, advogados), descoberta.csv (um número por linha, com a
# busca que o achou e se a parte encontrada confere com o credor), estado.json (para retomar).
import json, random, re, sys, time
import pandas as pd, requests
from comum import (carregar_estudo, Log, pedir, le_json, anexa_jsonl, le_jsonl, norm, so_digitos,
                   tribunal_do_cnj, Indisponivel, Definitivo)

if len(sys.argv) < 2: sys.exit("Uso: py coletar_djen.py estudos/<estudo>.json [--completar]")
E = carregar_estudo(sys.argv[1]); P = E["_pasta"]; D = P / "djen"; CFG = E["djen"]
log = Log(P, "djen")
URL = "https://comunicaapi.pje.jus.br/api/v1/comunicacao"
sessao = requests.Session()
sessao.headers.update({"Accept": "application/json, text/plain, */*", "Accept-Language": "pt-BR",
                       "Origin": "https://comunica.pje.jus.br", "Referer": "https://comunica.pje.jus.br/",
                       "User-Agent": "Mozilla/5.0 (Windows NT 10.0; rv:139.0) Gecko/20100101 Firefox/139.0"})
PAUSA = CFG.get("pausa_segundos", 1.5)
ARQ_COM, ARQ_BRUTA, ARQ_EST = D / "comunicacoes.jsonl", D / "descoberta_bruta.jsonl", D / "estado.json"
est = le_json(ARQ_EST, {"buscas_feitas": [], "numeros_feitos": []})
vistos = {c["id"] for c in le_jsonl(ARQ_COM)}

def salva_estado(): ARQ_EST.write_text(json.dumps(est, ensure_ascii=False), "utf-8")

def anos():
    a, b = int(E["periodo"][0][:4]), int(E["periodo"][1][:4])
    for y in range(max(a, 2020), b + 1):                      # o DJEN começa em 2020
        yield f"{y}-01-01" if y > a else E["periodo"][0], f"{y}-12-31" if y < b else E["periodo"][1]

def busca(params, rotulo):
    """Todas as páginas de uma consulta. Guarda as comunicações novas e devolve todas as da consulta."""
    itens, pag = [], 0
    while True:
        pag += 1
        r = pedir(sessao, "GET", URL, log, f"{rotulo} pág. {pag}", params={**params, "pagina": pag, "itensPorPagina": 100})
        lote = r.get("items", r.get("itens", [])) or []
        novos = [c for c in lote if c.get("id") not in vistos]
        anexa_jsonl(ARQ_COM, novos); vistos.update(c.get("id") for c in novos)
        itens += lote
        if len(lote) < 100 or len(itens) >= int(r.get("count", 0)): break
        time.sleep(PAUSA)
    time.sleep(PAUSA)
    return itens

def confere(item, aceitar, excluir, tipo="parte"):
    """A parte encontrada é mesmo a procurada? (a busca por nome do DJEN é aproximada: "Creditar" traz factorings).
    Para termos, confere no texto da intimação; para OAB, aceita (o filtro da API já é exato)."""
    if tipo == "termo": return bool(re.search(aceitar, norm(item.get("texto", ""))))
    if tipo == "advogado": return True
    nomes = [norm(d.get("nome")) for d in item.get("destinatarios") or []]
    achou = [n for n in nomes if re.search(aceitar, n) and not (excluir and re.search(excluir, n))]
    if achou: return True
    return not nomes and bool(re.search(aceitar, norm(item.get("texto", ""))))

def descobrir():
    trib = E["tribunal"]
    tarefas = []
    for c in CFG.get("partes", []):                           # credores ou outras partes de interesse
        c = {"rotulo": c, "nomes": [c]} if isinstance(c, str) else c
        aceitar = c.get("aceitar") or "|".join(re.escape(norm(n)) for n in c["nomes"])
        for nome in c["nomes"]:
            tarefas.append(("parte", c["rotulo"], {"nomeParte": nome, "siglaTribunal": trib}, aceitar, c.get("excluir")))
    for t in CFG.get("termos", []):                           # termos procurados no texto das intimações
        tarefas.append(("termo", t, {"texto": t, "siglaTribunal": trib}, re.escape(norm(t)), None))
    for a in CFG.get("advogados", []):                        # {"oab": "12345", "uf": "MG", "rotulo": "..."}
        tarefas.append(("advogado", a.get("rotulo", a["oab"]), {"numeroOab": a["oab"], "ufOab": a["uf"], "siglaTribunal": trib}, ".", None))
    log(f"DJEN ({trib}): descoberta com {len(tarefas)} buscas, período {E['periodo'][0]} a {E['periodo'][1]}.")
    for tipo, rotulo, params, aceitar, excluir in tarefas:
        for ini, fim in anos():
            chave = json.dumps([params, ini, fim], ensure_ascii=False, sort_keys=True)
            if chave in est["buscas_feitas"]: continue
            itens = busca({**params, "dataDisponibilizacaoInicio": ini, "dataDisponibilizacaoFim": fim}, f"{tipo} '{rotulo}' {ini[:4]}")
            anexa_jsonl(ARQ_BRUTA, [{"numero": so_digitos(i.get("numero_processo")), "tribunal": i.get("siglaTribunal"),
                                     "orgao": i.get("nomeOrgao"), "classe": i.get("nomeClasse"), "data": i.get("data_disponibilizacao"),
                                     "tipo_busca": tipo, "busca": rotulo, "confere": int(confere(i, aceitar, excluir, tipo)),
                                     "comunicacao_id": i.get("id")} for i in itens])
            est["buscas_feitas"].append(chave); salva_estado()
            log(f"{tipo} '{rotulo}' {ini[:4]}: {len(itens)} intimações.")
    consolidar()

def consolidar():
    b = pd.DataFrame(le_jsonl(ARQ_BRUTA))
    if b.empty: log("Nenhuma intimação encontrada."); return
    g = b.groupby("numero").agg(tribunal=("tribunal", "first"), orgao=("orgao", "last"), classe=("classe", "last"),
                                primeira=("data", "min"), ultima=("data", "max"), intimacoes=("comunicacao_id", "nunique"),
                                buscas=("busca", lambda s: "; ".join(sorted(set(s)))),
                                tipos=("tipo_busca", lambda s: "; ".join(sorted(set(s)))), confere=("confere", "max")).reset_index()
    g["tribunal"] = g["tribunal"].fillna(g["numero"].map(tribunal_do_cnj))
    # no_recorte: o órgão está no universo do estudo? (termos amplos, como "lei de usura", trazem o estado todo;
    # só os do recorte são completados no DJEN e buscados no DataJud, para não sobrecarregar as fontes)
    inc, exc = E["universo"].get("orgao_incluir"), E["universo"].get("orgao_excluir")
    g["no_recorte"] = g["orgao"].fillna("").map(lambda o: int((not inc or bool(re.search(inc, o))) and not (exc and re.search(exc, o))))
    g.to_csv(D / "descoberta.csv", index=False, encoding="utf-8-sig")
    ok = g[g.confere == 1]
    log(f"Descoberta: {len(g)} processos; {len(ok)} conferidos (parte ou termo de fato presente); "
        f"{int(ok.no_recorte.sum())} conferidos e dentro do recorte do estudo (serão completados).")
    for b, n in ok[ok.no_recorte == 1].assign(b=ok.buscas.str.split("; ")).explode("b").groupby("b").size().items():
        log(f"  {b}: {n} processos no recorte")

def completar():
    """Todas as intimações de cada processo do universo (descobertos pelo DJEN e, se pedido, os do DataJud)."""
    alvo = set()
    if (D / "descoberta.csv").exists():
        d = pd.read_csv(D / "descoberta.csv", dtype=str)
        rec = d["no_recorte"] == "1" if "no_recorte" in d else True
        alvo |= set(d.loc[(d["confere"] == "1") & (d["tribunal"] == E["tribunal"]) & rec, "numero"].map(so_digitos))
    modo = str(CFG.get("completar", "descobertos"))
    if modo != "descobertos":
        dj = set()
        for arq in P.glob(f"{E['prefixo']}_*.csv"):
            dj |= set(pd.read_csv(arq, dtype=str, usecols=["numeroProcesso"])["numeroProcesso"].map(so_digitos))
        if modo == "todos": alvo |= dj
        elif modo.startswith("amostra:"):
            n = int(modo.split(":")[1]); alvo |= set(random.Random(42).sample(sorted(dj), min(n, len(dj))))
    faltam = sorted(alvo - set(est["numeros_feitos"]))
    log(f"DJEN por número: {len(alvo)} processos no alvo ({modo}), {len(faltam)} a buscar.")
    for i, n in enumerate(faltam, 1):
        busca({"numeroProcesso": n}, f"processo {n}")
        est["numeros_feitos"].append(n)
        if i % 10 == 0 or i == len(faltam): salva_estado(); log(f"DJEN por número: {i} de {len(faltam)}")
    salva_estado()

try:
    completar() if "--completar" in sys.argv else descobrir()
except Indisponivel as e: salva_estado(); log(f"Encerrado: DJEN indisponível ({e}). Progresso salvo."); sys.exit(1)
except Definitivo as e: salva_estado(); log(f"Encerrado por erro que repetir não resolve: {e}"); sys.exit(2)
except KeyboardInterrupt: salva_estado(); log("Interrompido pelo usuário. Progresso salvo."); sys.exit(130)
