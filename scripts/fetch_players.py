"""Download footballers from Wikidata, country by country (resumable)."""
import json, os, sys, time
sys.path.insert(0, 'scripts')
from wd import q
OUT = "data/raw/by_country"; os.makedirs(OUT, exist_ok=True)
FB = "wd:Q937857"
BASIC = """SELECT ?p ?name ?sl ?birth ?death ?h WHERE {{ ?p wdt:P27 wd:{C}; wdt:P106 %s; wikibase:sitelinks ?sl . {F}
 OPTIONAL {{ ?p rdfs:label ?name FILTER(lang(?name)="en") }}
 OPTIONAL {{ ?p wdt:P569 ?birth }} OPTIONAL {{ ?p wdt:P570 ?death }} OPTIONAL {{ ?p wdt:P2048 ?h }} }}""" % FB
POS = """SELECT ?p ?pos WHERE {{ ?p wdt:P27 wd:{C}; wdt:P106 %s; wdt:P413 ?pos . {F} }}""" % FB
TEAMS = """SELECT ?p ?t ?s ?e WHERE {{ ?p wdt:P27 wd:{C}; wdt:P106 %s; p:P54 ?st . ?st ps:P54 ?t . {F}
 OPTIONAL {{ ?st pq:P580 ?s }} OPTIONAL {{ ?st pq:P582 ?e }} }}""" % FB
CITIZ = """SELECT ?p ?c WHERE {{ ?p wdt:P27 wd:{C}; wdt:P106 %s; wdt:P27 ?c . {F} }}""" % FB
SPLITS = ["", None]
RANGES = [(0,1950),(1950,1970),(1970,1985),(1985,1995),(1995,2015)]
def filt(a, b): return f'?p wdt:P569 ?bd . FILTER(YEAR(?bd)>={a} && YEAR(?bd)<{b})'
NOBIRTH = 'FILTER NOT EXISTS { ?p wdt:P569 ?x }'
def run(tpl, C, big):
    if not big:
        try: return q(tpl.format(C=C, F=""), tries=2)
        except RuntimeError: pass
    rows = []
    for a, b in RANGES: rows += q(tpl.format(C=C, F=filt(a, b)))
    rows += q(tpl.format(C=C, F=NOBIRTH))
    return rows
def short(r):
    return {k: (v["value"].rsplit('/', 1)[1] if v["type"] == "uri" else v["value"]) for k, v in r.items()}
countries = json.load(open("data/raw/countries.json"))
if "rev" in sys.argv: countries = countries[::-1]
for i, c in enumerate(countries):
    path = f"{OUT}/{c['qid']}.json"
    if os.path.exists(path): continue
    big = c["n"] > 6000
    t = time.time()
    try:
        data = {k: [short(r) for r in run(tpl, c["qid"], big)] for k, tpl in
                [("basic", BASIC), ("pos", POS), ("teams", TEAMS), ("citiz", CITIZ)]}
    except Exception as e:
        print(f"FAIL {c['qid']} {e}", flush=True); continue
    json.dump(data, open(path, "w", encoding="utf-8"))
    print(f"{i+1}/{len(countries)} {c['qid']} n={c['n']} rows={len(data['basic'])} {time.time()-t:.0f}s", flush=True)
    time.sleep(1)
print("DONE")
