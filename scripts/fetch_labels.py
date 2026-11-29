"""Fetch English names + info for teams, positions and countries referenced by players."""
import json, os, glob, sys, time
sys.path.insert(0, 'scripts')
from wd import q
teams, pos, ctry = set(), set(), set()
for f in glob.glob("data/raw/by_country/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    teams |= {r["t"] for r in d["teams"]}
    pos |= {r["pos"] for r in d["pos"]}
    ctry |= {r["c"] for r in d["citiz"]}
print(len(teams), len(pos), len(ctry), flush=True)
OUT = "data/raw/entities.json"
ent = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
def batch(ids, extra):
    ids = [i for i in ids if i not in ent]
    for k in range(0, len(ids), 400):
        chunk = ids[k:k+400]
        vals = " ".join("wd:" + i for i in chunk)
        rows = q(f"""SELECT ?x ?l ?type ?country ?league WHERE {{ VALUES ?x {{ {vals} }}
          OPTIONAL {{ ?x rdfs:label ?l FILTER(lang(?l)="en") }} {extra} }}""")
        for r in rows:
            x = r["x"]["value"].rsplit('/', 1)[1]
            e = ent.setdefault(x, {"l": "", "type": [], "country": [], "league": []})
            if "l" in r: e["l"] = r["l"]["value"]
            for key in ("type", "country", "league"):
                if key in r:
                    v = r[key]["value"].rsplit('/', 1)[1]
                    if v not in e[key]: e[key].append(v)
        for i in chunk: ent.setdefault(i, {"l": "", "type": [], "country": [], "league": []})
        json.dump(ent, open(OUT, "w", encoding="utf-8"))
        print(f"{len(ent)} entities", flush=True); time.sleep(0.5)
TEAM_EXTRA = "OPTIONAL { ?x wdt:P31 ?type } OPTIONAL { ?x wdt:P17 ?country } OPTIONAL { ?x wdt:P118 ?league }"
batch(sorted(pos | ctry), "")
batch(sorted(teams), TEAM_EXTRA)
# league names
leagues = {l for e in ent.values() for l in e["league"]}
batch(sorted(leagues), "OPTIONAL { ?x wdt:P17 ?country }")
print("DONE")
