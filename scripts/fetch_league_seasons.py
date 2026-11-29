"""Which clubs played in each top league in each season (Wikidata: season → participating team).
So "played in Serie A" means: played for a club in a year that club was in Serie A — not "a club that is in Serie A today".
Output: data/raw/league_seasons.json  {league_qid: {club_qid: [season start years]}}
"""
import json, sys
sys.path.insert(0, "scripts")
from wd import q
import questions as Q

out = {}
for l, _ in Q.LEAGUES:
    rows = q(f"""SELECT ?t ?y WHERE {{ ?s wdt:P3450 wd:{l}; wdt:P1923 ?t .
        OPTIONAL {{ ?s wdt:P580 ?st }} OPTIONAL {{ ?s wdt:P585 ?pt }} BIND(YEAR(COALESCE(?st, ?pt)) AS ?y) }}""")
    d = {}
    for r in rows:
        if "y" not in r: continue
        d.setdefault(r["t"]["value"].rsplit("/", 1)[1], set()).add(int(r["y"]["value"]))
    out[l] = {k: sorted(v) for k, v in d.items()}
    print(Q.nm(l), "clubs:", len(d), "seasons:", len({y for v in d.values() for y in v}), flush=True)
json.dump(out, open("data/raw/league_seasons.json", "w"))
