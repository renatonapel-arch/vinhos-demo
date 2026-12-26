"""Registra um vinho no app a partir dos links que o Renato manda no chat.

  python registrar.py casa  "<texto ou link do Vivino>"
  python registrar.py tomei "<texto ou link do Vivino>" [--onde "Restaurante X, com Fulano"] [--links "<maps> <instagram>"]
                            [--nota 4,3] [--impressao gostei_muito|bom_vinho|nao_gostei] [--data 2026-12-26]

Vinho que já está na lista é atualizado, não duplicado. VINHOS_API troca o endereço (teste local).
"""
import argparse, datetime as dt, json, os, re, sys, urllib.parse, urllib.request

API = os.environ.get("VINHOS_API", "https://vinhos.demos.napel.com.br/api")


def api(path, metodo="GET", corpo=None):
    req = urllib.request.Request(API + path, method=metodo, data=json.dumps(corpo).encode() if corpo is not None else None,
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ERRO {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}")


def id_vinho(link):  # /w/<id> identifica o vinho; o ano vem em ?year=
    m = re.search(r"/w/(\d+)", link or "")
    return m.group(1) if m else None


p = argparse.ArgumentParser()
p.add_argument("acao", choices=["casa", "tomei"])
p.add_argument("vivino")
p.add_argument("--onde", default="")
p.add_argument("--links", default="")
p.add_argument("--nota")
p.add_argument("--impressao", choices=["gostei_muito", "bom_vinho", "nao_gostei"])
p.add_argument("--data", default=dt.date.today().isoformat())
a = p.parse_args()

d = api("/vivino?url=" + urllib.parse.quote(a.vivino, safe=""))
if not d.get("nome"):
    sys.exit("ERRO: o Vivino não devolveu o nome do vinho")
chave = id_vinho(d["link_vivino"])
atual = next((v for v in api("/vinhos") if chave and id_vinho(v.get("link_vivino")) == chave), None)

novo = {"status_manual": "adega" if a.acao == "casa" else "bebido"}
if a.acao == "tomei":
    novo["tomei_em"] = a.data
    antes = atual or {}
    if atual and atual["status"] == "adega":
        novo["status_manual"] = "adega"  # tomou fora; a garrafa de casa continua lá
    if a.onde:
        novo["tomei_onde"] = " · ".join(dict.fromkeys(x for x in (antes.get("tomei_onde"), a.onde) if x))
    if a.links:
        novo["links_lugar"] = " ".join(dict.fromkeys(((antes.get("links_lugar") or "") + " " + a.links).split()))
    if a.nota:
        novo["minha_nota"] = float(a.nota.replace(",", "."))
    if a.impressao:
        novo["classificacao"] = a.impressao

if atual:
    v = api("/vinhos/" + atual["id"], "PUT", novo)
else:
    d["avaliacoes_vivino"] = d.pop("avaliacoes", None)
    v = api("/vinhos", "POST", {**d, **novo})
print("ATUALIZADO" if atual else "NOVO", json.dumps({k: v[k] for k in ("id", "nome", "safra", "status", "rating_vivino", "minha_nota",
      "classificacao", "tomei_onde", "tomei_em", "links_lugar", "link_vivino")}, ensure_ascii=False, indent=1))
