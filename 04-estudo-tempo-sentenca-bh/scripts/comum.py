# Funções comuns às coletas (DataJud e DJEN): leitura do estudo, log, normalização e pedidos com repetição.
import json, logging, pathlib, re, time, unicodedata
from datetime import date

try:                                    # certificados do Windows (antivírus que intercepta HTTPS); SSL segue verificado
    import truststore; truststore.inject_into_ssl()
except Exception:
    pass
import requests

RAIZ = pathlib.Path(__file__).parent

def carregar_estudo(caminho):
    """Lê o estudo.json e completa os padrões. Datas 'hoje' viram a data atual."""
    e = json.loads(pathlib.Path(caminho).read_text("utf-8"))
    e.setdefault("pasta", f"dados/{e['nome']}")
    e.setdefault("prefixo", e["nome"])
    ini, fim = e.get("periodo", ["2020-01-01", "hoje"])
    e["periodo"] = [ini, date.today().isoformat() if fim == "hoje" else fim]
    e.setdefault("datajud", {}); e.setdefault("djen", {}); e.setdefault("universo", {})
    pasta = RAIZ / e["pasta"]
    for sub in ("", "parcial", "djen"):
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    e["_pasta"] = pasta
    return e

def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9& ]", " ", s).split())

def so_digitos(s): return re.sub(r"\D", "", str(s or ""))

def mascara_cnj(n):
    n = so_digitos(n).zfill(20)
    return f"{n[:7]}-{n[7:9]}.{n[9:13]}.{n[13]}.{n[14:16]}.{n[16:]}"

def tribunal_do_cnj(n):
    """Segmentos J e TR do número CNJ -> sigla (só justiça estadual, trabalho e federal)."""
    n = so_digitos(n).zfill(20); j, tr = n[13], n[14:16]
    ufs = "ac al ap am ba ce dft es go ma mt ms mg pa pb pr pe pi rj rn rs ro rr sc se sp to".split()
    if j == "8": return "TJ" + ufs[int(tr) - 1].upper()
    if j == "5": return f"TRT{int(tr)}"
    if j == "4": return f"TRF{int(tr)}"
    return None

class Log:
    def __init__(self, pasta, nome):
        self.arq = pathlib.Path(pasta) / f"log_{nome}.md"
        logging.basicConfig(filename=pathlib.Path(pasta) / "log_detalhado.txt", level=logging.INFO,
                            format="%(asctime)s %(levelname)s %(name)s: %(message)s", encoding="utf-8")
    def __call__(self, msg):
        linha = f"- {time.strftime('%d/%m/%Y %H:%M')} {msg}"
        print(linha, flush=True)
        with open(self.arq, "a", encoding="utf-8") as f: f.write(linha + "\n")

class Indisponivel(Exception): pass
class Definitivo(Exception): pass
class Lento(Exception): pass

def pedir(sessao, metodo, url, log, rotulo, avisa_lento=False, espera=30, espera_max=600, max_falhas=40, **kw):
    """Repete o pedido até passar. 4xx definitivos param; 429/5xx/timeout esperam (30 s, dobrando até 10 min)."""
    falhas = 0
    while True:
        lento = False
        try:
            r = sessao.request(metodo, url, timeout=(30, 180), **kw)
            if r.ok: return r.json()
            passageiro = r.status_code == 429 or any(t in r.text for t in ("task_cancelled_exception", "es_rejected_execution_exception"))
            motivo = f"HTTP {r.status_code}"
            logging.error("%s: %s %s", rotulo, motivo, r.text[:400])
            if r.status_code in (400, 401, 403, 404) and not passageiro:
                raise Definitivo(f"{rotulo}: {motivo} {r.text[:200]}")
            lento = r.status_code in (502, 503, 504)
        except (requests.exceptions.RequestException, ValueError) as e:
            motivo = type(e).__name__; logging.error("%s: %s", rotulo, e)
            lento = isinstance(e, requests.exceptions.Timeout)
        if lento and avisa_lento: raise Lento(motivo)
        falhas += 1
        if falhas >= max_falhas: raise Indisponivel(f"{rotulo}: {falhas} falhas seguidas ({motivo})")
        if falhas == 1 or falhas % 5 == 0: log(f"{rotulo}: {motivo}, falha {falhas}; nova tentativa em {max(espera // 60, 1)} min.")
        time.sleep(espera); espera = min(espera * 2, espera_max)

def le_json(arq, padrao):
    arq = pathlib.Path(arq)
    return json.loads(arq.read_text("utf-8")) if arq.exists() else padrao

def anexa_jsonl(arq, docs):
    with open(arq, "a", encoding="utf-8") as f:
        for d in docs: f.write(json.dumps(d, ensure_ascii=False, default=str) + "\n")

def le_jsonl(arq):
    arq = pathlib.Path(arq)
    if not arq.exists(): return []
    with open(arq, encoding="utf-8") as f: return [json.loads(l) for l in f if l.strip()]
