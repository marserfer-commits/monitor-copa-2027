"""Gera radar.json a partir das exportacoes do painel.
Uso: python3 -I atualizar_radar.py RADAR RADAR_RUNS   (arquivos com um documento JSON por linha)"""
import json, re, sys, pathlib
KEYS = ("title", "title_en", "summary", "summary_en", "theme", "city", "place", "date", "time", "network",
        "reports", "status", "level", "check", "check_en", "url", "addedAt")
RUN = ("at", "summary", "summary_en")
THEMES = {"filas", "protestos", "crime", "golpes", "transporte", "drones", "hostilidade", "vistos"}
CITIES = {"Belo Horizonte", "Brasília", "Fortaleza", "Porto Alegre", "Recife", "Rio de Janeiro", "Salvador", "São Paulo", "Nacional"}
STATUS = {"confirmado", "provavel", "nao_confirmado"}

def docs(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if line.strip().startswith("{"):
            d = json.loads(line)
            if isinstance(d.get("id"), str) and isinstance(d.get("data"), dict):
                out.append(d)
    return out

def pick(d, keys):
    return {"id": d["id"], "data": {k: d["data"][k] for k in keys if k in d["data"]}}

out, errors = [], []
for d in docs(sys.argv[1]):
    x = d["data"]
    if x.get("public") is not True:
        continue
    text = " ".join(str(x.get(k, "")) for k in KEYS if k != "url")
    if x.get("theme") not in THEMES or x.get("city") not in CITIES or x.get("status") not in STATUS \
            or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(x.get("date"))):
        errors.append(f"{d['id']}: campo invalido")
    elif re.search(r"(?<!\w)@\w", text):
        errors.append(f"{d['id']}: contem nome de perfil")
    elif x.get("url") and not str(x["url"]).startswith("https://"):
        errors.append(f"{d['id']}: link invalido")
    else:
        out.append(pick(d, KEYS))
if errors:
    sys.exit("ERRO, radar.json nao foi alterado:\n" + "\n".join(errors))
runs = sorted((pick(d, RUN) for d in docs(sys.argv[2])), key=lambda d: str(d["data"].get("at")))[-1:]
out.sort(key=lambda d: (d["data"]["date"], str(d["data"].get("time", ""))), reverse=True)
pathlib.Path(__file__).resolve().parent.joinpath("radar.json").write_text(
    json.dumps({"radar": out, "radar_runs": runs}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"radar.json gravado: {len(out)} relatos")
