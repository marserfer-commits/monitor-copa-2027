"""Gera data.json a partir das exportacoes do banco do painel.
Uso: python3 -I atualizar.py NEWS RUNS CONFIG   (arquivos com um documento JSON por linha)"""
import json, re, sys, pathlib
CATS = {"seguranca", "protestos", "governo", "organizacao", "cidades", "leis"}
NEWS = ("title", "title_en", "summary", "summary_en", "why", "why_en", "category", "level",
        "cities", "teams", "source", "url", "date", "addedAt")
RUN = ("at", "summary", "summary_en", "top", "added")

def docs(path):
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("{"):
            continue
        d = json.loads(line)
        if isinstance(d.get("id"), str) and isinstance(d.get("data"), dict):
            out.append(d)
    return out

def pick(d, keys):
    return {"id": d["id"], "data": {k: d["data"][k] for k in keys if k in d["data"]}}

here = pathlib.Path(__file__).resolve().parent
target = here / "data.json"
news = [pick(d, NEWS) for d in docs(sys.argv[1])
        if re.fullmatch(r"\d{4}-\d\d-\d\d", str(d["data"].get("date")))
        and str(d["data"].get("url", "")).startswith("https://")
        and d["data"].get("category") in CATS]
runs = sorted((pick(d, RUN) for d in docs(sys.argv[2])), key=lambda d: str(d["data"].get("at")))[-1:]
config = []
for d in docs(sys.argv[3]):
    if d["id"] == "sources":
        config.append({"id": "sources", "data": {"groups": [
            {k: g[k] for k in ("name", "name_en", "items") if k in g} for g in d["data"]["groups"]]}})
    elif d["id"] == "teams":
        config.append({"id": "teams", "data": d["data"]})
old = len(json.loads(target.read_text(encoding="utf-8"))["news"]) if target.exists() else 0
if not runs or len(config) != 2 or len(news) < max(1, min(old, 500) - 5):
    sys.exit(f"ERRO: dados incompletos (noticias: {len(news)}, antes: {old}). data.json nao foi alterado.")
news.sort(key=lambda d: (d["data"]["date"], str(d["data"].get("addedAt"))), reverse=True)
target.write_text(json.dumps({"news": news, "runs": runs, "config": config}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"data.json gravado: {len(news)} noticias, ultima verificacao {runs[0]['data'].get('at')}")
