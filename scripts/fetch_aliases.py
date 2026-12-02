"""Other names a player is known by (Wikidata English aliases + nicknames): "Zlatan", "CR7", "Kaká"...
Only for players famous enough (fame >= 12) to be typed by a nickname.
Output: data/raw/aliases.json {player_qid: [alias, ...]}"""
import json, sys, os
sys.path.insert(0, "scripts")
from wd import q
P = json.load(open("data/players.json", encoding="utf-8"))
ids = [p["id"] for p in P if p["fame"] >= 12]
path = "data/raw/aliases.json"
out = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
todo = [i for i in ids if i not in out]
print("players:", len(ids), "to fetch:", len(todo), flush=True)
for k in range(0, len(todo), 400):
    chunk = todo[k:k + 400]
    rows = q("SELECT ?p ?a WHERE { VALUES ?p { " + " ".join("wd:" + i for i in chunk) + """ }
      { ?p skos:altLabel ?a FILTER(LANG(?a) IN ("en","mul")) } UNION { ?p wdt:P1449 ?a } }""")
    for i in chunk: out.setdefault(i, [])
    for r in rows:
        i = r["p"]["value"].rsplit("/", 1)[1]; a = r["a"]["value"]
        if a not in out[i]: out[i].append(a)
    if k % 4000 == 0:
        json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False); print(k, flush=True)
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False)
print("done", sum(len(v) for v in out.values()), "aliases")
