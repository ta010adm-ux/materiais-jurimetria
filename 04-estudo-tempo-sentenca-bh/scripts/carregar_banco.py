# Carrega as coletas (DataJud em CSV + DJEN em jsonl) num banco DuckDB com esquema, tabelas de referência e views.
# Uso: py carregar_banco.py estudos/<estudo>.json [data_corte]   (ou, no formato antigo: py carregar_banco.py [pasta] [data_corte])
#      -> <pasta>/jurimetria.duckdb, recriado do zero a cada execução a partir dos brutos (que nunca são alterados).
import ast, glob, json, re, sys, unicodedata
from datetime import datetime
import duckdb, pandas as pd

# Padrões do estudo original (varas cíveis de BH); um estudo.json pode trocar tudo isto.
PASTA, PRE, CORTE = "dados/estudo_bh", "bh3", datetime.now().strftime("%Y-%m-%d")
PERIODO = ("1900-01-01", "2999-12-31")                          # ajuizamento: o estudo.json restringe
UNIVERSO = {"graus": ["G1"], "orgao_incluir": r"Vara C[ií]vel", "orgao_excluir": r"Juizado|JESP|Fazenda|Sucess|Fam[ií]lia|Inf[aâ]ncia",
            "fonte": "todos"}                                   # "todos" | "djen" (só processos confirmados pela busca no DJEN)
CREDORES = []                                                   # [(rótulo, regex sobre o nome normalizado)]

def configurar(argv):
    """Lê os argumentos: estudo.json (formato novo) ou pasta (formato antigo)."""
    global PASTA, PRE, CORTE, UNIVERSO, PERIODO
    args = [a for a in argv[1:] if not a.startswith("--")]
    if args and args[0].endswith(".json"):
        from comum import carregar_estudo
        e = carregar_estudo(args[0])
        PASTA, PRE = str(e["_pasta"]), e["prefixo"]
        UNIVERSO = {**UNIVERSO, **e.get("universo", {})}
        PERIODO = tuple(e["periodo"])          # processos que o DJEN acha podem ter sido ajuizados antes do período
        for c in e["djen"].get("partes", []):
            c = {"rotulo": c, "nomes": [c]} if isinstance(c, str) else c
            CREDORES.append((c["rotulo"], c.get("aceitar") or "|".join(re.escape(norm_txt(n)) for n in c["nomes"]), c.get("excluir")))
    elif args:
        PASTA = args[0]
    if len(args) > 1: CORTE = args[1]

def norm_txt(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9& ]", " ", s).split())

PJ = re.compile(r"\b(ltda|s a|sa|s/a|eireli|epp|me|mei|banco|cooperativa|associacao|fundacao|instituto|sociedade|companhia|cia|"
                r"condominio|municipio|estado de|uniao|fazenda|ministerio|universidade|faculdade|colegio|escola|centro|"
                r"servicos|comercio|industria|participacoes|financeira|credito|seguros|telefonica|telecom)\b")
def mascara(nome):
    """Pessoa física vira código (LGPD); pessoa jurídica fica identificada."""
    import hashlib
    n = norm_txt(nome)
    return (nome, True) if PJ.search(n) else ("PF_" + hashlib.sha1(n.encode()).hexdigest()[:10], False)

def ler(v):
    if isinstance(v, (list, dict)): return v
    if v is None or (isinstance(v, float) and pd.isna(v)): return None
    try: return json.loads(v)
    except Exception:
        try: return ast.literal_eval(v)
        except Exception: return None

def norm(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
def espaco(s): return " ".join(str(s).split()) if s else None

def data(s):  # o DataJud usa ISO e AAAAMMDDhhmmss; tudo vira timestamp sem fuso
    if s is None or (isinstance(s, float) and pd.isna(s)): return None
    s = str(s)
    if re.fullmatch(r"\d{14}", s): return datetime.strptime(s, "%Y%m%d%H%M%S")
    d = pd.to_datetime(s[:19], errors="coerce")
    return None if pd.isna(d) else d.to_pydatetime()

def achata(l):  # assuntos às vezes vêm aninhados: [[{...}], {...}]
    for a in (l if isinstance(l, list) else [l]):
        if isinstance(a, list): yield from achata(a)
        elif isinstance(a, dict): yield a

# ---------- 1. Esquema (DDL): é o que vai para o catálogo (metadados) do SGBD ----------
DDL = """
CREATE TABLE coletas (arquivo VARCHAR PRIMARY KEY, linhas INTEGER, carregado_em TIMESTAMP);
CREATE TABLE parametros (nome VARCHAR PRIMARY KEY, valor VARCHAR);

-- Tabelas de referência (dicionário de códigos da TPU do CNJ, montado a partir dos códigos observados)
CREATE TABLE classes   (codigo INTEGER PRIMARY KEY, nome VARCHAR NOT NULL);
CREATE TABLE assuntos  (codigo INTEGER PRIMARY KEY, nome VARCHAR NOT NULL);
CREATE TABLE orgaos    (codigo INTEGER PRIMARY KEY, nome VARCHAR, municipio_ibge INTEGER,
                        vara_civel_comum BOOLEAN NOT NULL);   -- = órgão dentro do universo do estudo (nome mantido por compatibilidade)
CREATE TABLE tipos_movimento (
    codigo          INTEGER PRIMARY KEY,
    nome            VARCHAR NOT NULL,
    grupo_sentenca  VARCHAR,          -- NULL = não é sentença; senão: Procedência, Improcedência, Acordo...
    conclusao       BOOLEAN NOT NULL, -- autos conclusos ao juiz
    ato_juiz        BOOLEAN NOT NULL  -- despacho, decisão ou sentença
);

-- Dados (um registro do DataJud = um processo num grau e num órgão)
CREATE TABLE processos (
    id_datajud          VARCHAR PRIMARY KEY,
    numero_cnj          VARCHAR(20) NOT NULL,
    grau                VARCHAR(3)  NOT NULL,
    classe_codigo       INTEGER REFERENCES classes(codigo),
    orgao_codigo        INTEGER REFERENCES orgaos(codigo),
    tribunal            VARCHAR(10),
    sistema             VARCHAR,
    formato             VARCHAR,
    nivel_sigilo        INTEGER,
    data_ajuizamento    TIMESTAMP,
    data_ult_atualizacao TIMESTAMP,
    arquivo             VARCHAR REFERENCES coletas(arquivo)
);
CREATE TABLE processo_assuntos (
    id_datajud    VARCHAR REFERENCES processos(id_datajud),
    assunto_codigo INTEGER REFERENCES assuntos(codigo),
    PRIMARY KEY (id_datajud, assunto_codigo)
);
CREATE TABLE movimentos (
    id_datajud  VARCHAR REFERENCES processos(id_datajud),
    seq         INTEGER,
    data_hora   TIMESTAMP,
    codigo      INTEGER REFERENCES tipos_movimento(codigo),
    complementos JSON,
    PRIMARY KEY (id_datajud, seq)
);
"""

# ---------- 2. Regras de classificação dos tipos de movimento (auditáveis, aplicadas por código) ----------
NAO_SENTENCA = re.compile(r"(julgamento em diligencia|extincao da execucao|cumprimento da sentenca|desistencia de recurso)")
SENTENCA = re.compile(r"^(procedencia|improcedencia|homologacao de transacao|homologacao de acordo|"
                      r"extincao|indeferimento da peticao inicial|desistencia|julgamento|"
                      r"resolucao do merito|sem resolucao|com resolucao|prescricao|decadencia)")
ATO_JUIZ = re.compile(r"(despacho|mero expediente|decis|liminar|tutela|saneamento|julgamento|procedencia|improcedencia|extincao|homologacao)")
def grupo_sentenca(nome):
    n = norm(nome)
    if not SENTENCA.match(n) or NAO_SENTENCA.search(n): return None
    if n.startswith("improcedencia do pedido e"): return "Outros"
    for k, v in [("procedencia em parte", "Proc. em parte"), ("procedencia", "Procedência"), ("improcedencia", "Improcedência"),
                 ("homologacao", "Acordo"), ("desistencia", "Extinção s/ mérito"), ("indeferimento", "Extinção s/ mérito")]:
        if n.startswith(k): return v
    return "Outros"

def main():
    configurar(sys.argv)
    BANCO = f"{PASTA}/jurimetria.duckdb"
    # ---------- 3. Leitura dos CSVs e montagem das tabelas ----------
    arqs = sorted(glob.glob(f"{PASTA}/{PRE}_*.csv"))           # mensais (filtros) + _por_numero (descobertos pelo DJEN)
    if not arqs: sys.exit(f"Nenhum {PRE}_*.csv em {PASTA}")
    P, PA, M, coletas = [], [], [], []
    classes, assuntos, orgaos, tipos = {}, {}, {}, {}
    vistos = set()
    for arq in arqs:
        d = pd.read_csv(arq, dtype=str)
        nome_arq = arq.replace("\\", "/").split("/")[-1]
        coletas.append((nome_arq, len(d), datetime.now()))
        for r in d.to_dict("records"):
            pid = r.get("id")
            if not pid or pid in vistos: continue          # o mesmo registro pode vir em dois meses
            vistos.add(pid)
            cl, og = ler(r.get("classe")) or {}, ler(r.get("orgaoJulgador")) or {}
            if cl.get("codigo") is not None: classes[int(cl["codigo"])] = cl.get("nome") or classes.get(int(cl["codigo"]), "")
            oc = og.get("codigo")
            if oc is not None:
                oc = int(oc); nm = espaco(og.get("nome"))
                if nm or oc not in orgaos: orgaos[oc] = (nm or (orgaos.get(oc) or (None,))[0], og.get("codigoMunicipioIBGE"))
            P.append((pid, r["numeroProcesso"], r.get("grau"), cl.get("codigo"), oc, r.get("tribunal"),
                      (ler(r.get("sistema")) or {}).get("nome"), (ler(r.get("formato")) or {}).get("nome"),
                      int(float(r["nivelSigilo"])) if r.get("nivelSigilo") not in (None, "") and not pd.isna(r.get("nivelSigilo")) else None,
                      data(r.get("dataAjuizamento")), data(r.get("dataHoraUltimaAtualizacao")), nome_arq))
            for a in {int(a["codigo"]): a for a in achata(ler(r.get("assuntos")) or []) if a.get("codigo") is not None}.values():
                assuntos[int(a["codigo"])] = a.get("nome") or ""
                PA.append((pid, int(a["codigo"])))
            for i, m in enumerate(sorted(ler(r.get("movimentos")) or [], key=lambda m: str(m.get("dataHora")))):
                if m.get("codigo") is None: continue
                c = int(m["codigo"]); nm = m.get("nome") or ""
                tipos.setdefault(c, {}); tipos[c][nm] = tipos[c].get(nm, 0) + 1
                M.append((pid, i, data(m.get("dataHora")), c, json.dumps(m.get("complementosTabelados"), ensure_ascii=False) if m.get("complementosTabelados") else None))

    civel = lambda n: bool(n) and bool(re.search(UNIVERSO["orgao_incluir"], n)) and not (
        UNIVERSO.get("orgao_excluir") and re.search(UNIVERSO["orgao_excluir"], n))
    tipos_rows = []
    for c, nomes in tipos.items():
        nm = max(nomes, key=nomes.get)                      # nome mais frequente do código
        tipos_rows.append((c, nm, grupo_sentenca(nm), norm(nm).startswith("conclus"), bool(ATO_JUIZ.search(norm(nm)))))
    inconsistentes = {c: n for c, n in tipos.items() if len(n) > 1}

    # ---------- 4. Gravação ----------
    import os
    if os.path.exists(BANCO): os.remove(BANCO)
    con = duckdb.connect(BANCO)
    con.execute(DDL)
    ins = lambda t, rows, cols: con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' * cols)})", rows) if rows else None
    ins("coletas", coletas, 3)
    ins("parametros", [("data_corte", CORTE), ("fonte", "API pública do DataJud (CNJ) + DJEN"),
                       ("graus", ",".join(UNIVERSO["graus"])), ("universo_fonte", UNIVERSO["fonte"]),
                       ("periodo_inicio", PERIODO[0]), ("periodo_fim", PERIODO[1])], 2)
    ins("classes", list(classes.items()), 2)
    ins("assuntos", list(assuntos.items()), 2)
    ins("orgaos", [(c, n, m, civel(n)) for c, (n, m) in orgaos.items()], 4)
    ins("tipos_movimento", tipos_rows, 5)
    con.register("p_df", pd.DataFrame(P)); con.execute("INSERT INTO processos SELECT * FROM p_df")
    con.register("pa_df", pd.DataFrame(PA)); con.execute("INSERT INTO processo_assuntos SELECT * FROM pa_df")
    con.register("m_df", pd.DataFrame(M)); con.execute("INSERT INTO movimentos SELECT * FROM m_df")
    carregar_djen(con, arqs)

    # ---------- 5. Views: as perguntas do estudo, escritas uma vez em SQL ----------
    con.execute("""
    -- Universo do estudo: 1º grau, varas cíveis comuns de BH, um registro por número CNJ (o mais recente)
    CREATE VIEW vw_processos_estudo AS
    SELECT * EXCLUDE (ordem) FROM (
      SELECT p.*, o.nome AS vara, c.nome AS classe, year(p.data_ajuizamento) AS ano,
             row_number() OVER (PARTITION BY p.numero_cnj ORDER BY p.data_ult_atualizacao DESC) AS ordem
      FROM processos p JOIN orgaos o ON o.codigo = p.orgao_codigo LEFT JOIN classes c ON c.codigo = p.classe_codigo
      WHERE list_contains(string_split((SELECT valor FROM parametros WHERE nome = 'graus'), ','), p.grau)
        AND o.vara_civel_comum
        AND p.data_ajuizamento >= (SELECT valor FROM parametros WHERE nome = 'periodo_inicio')::TIMESTAMP
        AND p.data_ajuizamento <  (SELECT valor FROM parametros WHERE nome = 'periodo_fim')::TIMESTAMP + INTERVAL 1 DAY
        AND ((SELECT valor FROM parametros WHERE nome = 'universo_fonte') <> 'djen'
             OR p.numero_cnj IN (SELECT numero_cnj FROM origem WHERE djen)))
    WHERE ordem = 1;

    -- 1ª sentença de cada processo do estudo (classificada por código de movimento)
    CREATE VIEW vw_primeira_sentenca AS
    SELECT id_datajud, data_hora AS data_sentenca, nome AS tipo_sentenca, grupo_sentenca FROM (
      SELECT m.id_datajud, m.data_hora, t.nome, t.grupo_sentenca,
             row_number() OVER (PARTITION BY m.id_datajud ORDER BY m.data_hora, m.seq) AS ordem
      FROM movimentos m JOIN tipos_movimento t ON t.codigo = m.codigo
      WHERE t.grupo_sentenca IS NOT NULL AND m.id_datajud IN (SELECT id_datajud FROM vw_processos_estudo))
    WHERE ordem = 1;

    -- Tempo até a 1ª sentença, com censura na data de corte (evento = 0: ainda sem sentença)
    CREATE VIEW vw_tempo_sentenca AS
    SELECT e.numero_cnj, e.id_datajud, e.vara, e.classe, e.ano, e.data_ajuizamento, s.data_sentenca,
           s.tipo_sentenca, s.grupo_sentenca,
           (s.data_sentenca IS NOT NULL)::INTEGER AS evento,
           (date_diff('second', e.data_ajuizamento,
                     coalesce(s.data_sentenca, (SELECT valor FROM parametros WHERE nome = 'data_corte')::TIMESTAMP)) // 86400) AS dias,  -- dias completos
           EXISTS (SELECT 1 FROM processo_assuntos a WHERE a.id_datajud = e.id_datajud AND a.assunto_codigo = 12925) AS financ_estud,
           cr.credores, coalesce(o.datajud_filtro, true) AS achado_pelo_datajud, coalesce(o.djen, false) AS achado_pelo_djen
    FROM vw_processos_estudo e LEFT JOIN vw_primeira_sentenca s USING (id_datajud)
    LEFT JOIN (SELECT numero_cnj, string_agg(DISTINCT credor, '; ') AS credores FROM partes WHERE credor IS NOT NULL
               GROUP BY numero_cnj) cr USING (numero_cnj)
    LEFT JOIN origem o USING (numero_cnj)
    WHERE e.data_ajuizamento IS NOT NULL                                        -- sem data de início não há tempo
      AND coalesce(s.data_sentenca, e.data_ajuizamento) >= e.data_ajuizamento     -- sentença antes do ajuizamento = erro
      AND coalesce(s.data_sentenca, e.data_ajuizamento) <= (SELECT valor FROM parametros WHERE nome = 'data_corte')::TIMESTAMP;

    -- Tempo do juiz: da conclusão ao 1º ato do juiz, antes de nova conclusão
    CREATE VIEW vw_tempo_juiz AS
    SELECT numero_cnj, vara, data_conclusao, data_ato, ato, date_diff('second', data_conclusao, data_ato) // 86400 AS dias FROM (
      SELECT e.numero_cnj, e.vara, t.conclusao, m.data_hora AS data_conclusao,
             lead(m.data_hora) OVER w AS data_ato, lead(t.nome) OVER w AS ato, lead(t.conclusao) OVER w AS prox_conclusao
      FROM movimentos m JOIN tipos_movimento t ON t.codigo = m.codigo
      JOIN vw_processos_estudo e ON e.id_datajud = m.id_datajud
      WHERE t.conclusao OR t.ato_juiz
      WINDOW w AS (PARTITION BY m.id_datajud ORDER BY m.data_hora, m.seq))
    WHERE conclusao AND NOT prox_conclusao AND data_ato >= data_conclusao;
    """)
    con.close()

    # ---------- 6. Relatório da carga ----------
    con = duckdb.connect(BANCO, read_only=True)
    q = lambda s: con.execute(s).fetchall()
    print(f"Banco criado: {BANCO}")
    for t in ["coletas", "classes", "assuntos", "orgaos", "tipos_movimento", "processos", "processo_assuntos", "movimentos",
              "origem", "comunicacoes", "partes", "advogados"]:
        print(f"  {t:18s} {q(f'SELECT count(*) FROM {t}')[0][0]:>9,} linhas")
    n, ev = q("SELECT count(*), sum(evento) FROM vw_tempo_sentenca")[0]
    print(f"Estudo (vw_tempo_sentenca): {n:,} processos, {ev:,} com sentença.")
    cobertura(con, PASTA)
    print(f"Tipos de movimento classificados como sentença: {q('SELECT count(*) FROM tipos_movimento WHERE grupo_sentenca IS NOT NULL')[0][0]}"
          f" (confira em tipos_movimento). Códigos com mais de um nome: {len(inconsistentes)}.")

DDL_DJEN = """
CREATE TABLE origem (            -- quem descobriu cada processo
    numero_cnj VARCHAR(20) PRIMARY KEY, datajud_filtro BOOLEAN, datajud_numero BOOLEAN, djen BOOLEAN,
    djen_buscas VARCHAR, no_datajud BOOLEAN);
CREATE TABLE comunicacoes (      -- intimações publicadas no DJEN (texto integral: não publicar a base)
    id BIGINT PRIMARY KEY, numero_cnj VARCHAR(20), data DATE, tribunal VARCHAR(10), orgao VARCHAR, classe VARCHAR,
    tipo_comunicacao VARCHAR, tipo_documento VARCHAR, texto VARCHAR, link VARCHAR);
CREATE TABLE partes (            -- pessoa física mascarada (LGPD); pessoa jurídica identificada
    numero_cnj VARCHAR(20), nome VARCHAR, polo VARCHAR(1), pessoa_juridica BOOLEAN, credor VARCHAR,
    PRIMARY KEY (numero_cnj, nome, polo));
CREATE TABLE advogados (numero_cnj VARCHAR(20), nome VARCHAR, oab VARCHAR, uf VARCHAR(2), PRIMARY KEY (numero_cnj, oab, uf));
"""

def carregar_djen(con, arqs):
    """Lê djen/comunicacoes.jsonl e djen/descoberta.csv (se existirem) e monta origem, comunicações, partes e advogados."""
    import os, re as _re
    con.execute(DDL_DJEN)
    dj_filtro = set(); dj_num = set()
    for arq in arqs:
        nums = set(pd.read_csv(arq, dtype=str, usecols=["numeroProcesso"])["numeroProcesso"].str.replace(r"\D", "", regex=True))
        (dj_num if arq.endswith("_por_numero.csv") else dj_filtro).update(nums)
    desc_arq, com_arq = f"{PASTA}/djen/descoberta.csv", f"{PASTA}/djen/comunicacoes.jsonl"
    desc = pd.read_csv(desc_arq, dtype=str) if os.path.exists(desc_arq) else pd.DataFrame(columns=["numero", "confere", "buscas"])
    desc = desc[desc["confere"] == "1"]
    djen = dict(zip(desc["numero"].str.zfill(20), desc["buscas"]))
    todos = dj_filtro | dj_num | set(djen)
    ins = lambda t, rows, n: con.executemany(f"INSERT OR IGNORE INTO {t} VALUES ({','.join('?' * n)})", rows) if rows else None
    ins("origem", [(n, n in dj_filtro, n in dj_num, n in djen, djen.get(n), n in dj_filtro or n in dj_num) for n in sorted(todos)], 6)
    if not os.path.exists(com_arq): return
    com, partes, advs = [], {}, set()
    texto_limpo = lambda t: " ".join(_re.sub(r"<[^>]+>", " ", str(t or "")).split())
    with open(com_arq, encoding="utf-8") as f:
        for l in f:
            if not l.strip(): continue
            c = json.loads(l); n = _re.sub(r"\D", "", str(c.get("numero_processo", ""))).zfill(20)
            com.append((c.get("id"), n, c.get("data_disponibilizacao"), c.get("siglaTribunal"), c.get("nomeOrgao"), c.get("nomeClasse"),
                        c.get("tipoComunicacao"), c.get("tipoDocumento"), texto_limpo(c.get("texto")), c.get("link")))
            for d in c.get("destinatarios") or []:
                nome, pj = mascara(d.get("nome"))
                cred = next((r for r, ac, ex in CREDORES if pj and _re.search(ac, norm_txt(nome)) and not (ex and _re.search(ex, norm_txt(nome)))), None)
                partes[(n, nome, d.get("polo"))] = (n, nome, d.get("polo"), pj, cred)
            for a in c.get("destinatarioadvogados") or []:
                a = a.get("advogado") or {}
                advs.add((n, a.get("nome"), str(a.get("numero_oab")), a.get("uf_oab")))
    ins("comunicacoes", com, 10); ins("partes", list(partes.values()), 5); ins("advogados", sorted(advs), 4)

def cobertura(con, pasta):
    """Quanto cada fonte achou sozinha: mede o que a busca por assunto (DataJud) e por parte (DJEN) perdem."""
    q = lambda s: con.execute(s).fetchall()
    if not q("SELECT count(*) FROM origem WHERE djen")[0][0]: return
    t = con.execute("""
      SELECT CASE WHEN datajud_filtro AND djen THEN 'as duas fontes'
                  WHEN datajud_filtro THEN 'só DataJud (filtros)'
                  WHEN djen AND datajud_numero THEN 'só DJEN (completado no DataJud pelo número)'
                  ELSE 'só DJEN (ainda sem registro no DataJud)' END AS origem, count(*) AS processos
      FROM origem GROUP BY 1 ORDER BY 2 DESC""").df()
    t.to_csv(f"{pasta}/cobertura_fontes.csv", index=False)
    print("Cobertura por fonte (todos os graus e órgãos coletados):"); print(t.to_string(index=False))
    u = con.execute("""
      SELECT CASE WHEN achado_pelo_datajud AND achado_pelo_djen THEN 'as duas fontes'
                  WHEN achado_pelo_datajud THEN 'só DataJud (filtros)' ELSE 'só DJEN' END AS origem,
             count(*) AS processos, sum(evento) AS com_sentenca
      FROM vw_tempo_sentenca GROUP BY 1 ORDER BY 2 DESC""").df()
    u.to_csv(f"{pasta}/cobertura_universo.csv", index=False)
    print("Cobertura dentro do universo analisado (grau, varas e período do estudo):"); print(u.to_string(index=False))
    c = con.execute("""
      SELECT credor, count(DISTINCT p.numero_cnj) AS processos,
             count(DISTINCT p.numero_cnj) FILTER (WHERE o.datajud_filtro) AS achados_pelos_filtros_do_datajud
      FROM partes p JOIN origem o USING (numero_cnj) WHERE credor IS NOT NULL GROUP BY credor ORDER BY processos DESC""").df()
    if len(c):
        c["perdidos_pelo_filtro_%"] = (100 * (1 - c.achados_pelos_filtros_do_datajud / c.processos)).round(1)
        c.to_csv(f"{pasta}/cobertura_credores.csv", index=False)
        print("Processos por credor e quanto o filtro de assunto do DataJud deixou de fora:"); print(c.to_string(index=False))

if __name__ == "__main__":
    main()
