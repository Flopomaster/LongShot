"""Link Transfermarkt to Wikidata: club IDs (P7223) and player IDs (P2446).
Output: data/raw/tm_ids.json {"clubs": {tm_id: qid}, "players": {tm_id: qid}}"""
import json, sys
sys.path.insert(0, "scripts")
from wd import q
out = {"clubs": {}, "players": {}}
for key, prop in (("clubs", "P7223"), ("players", "P2446")):
    off = 0
    while True:
        rows = q(f"SELECT ?x ?id WHERE {{ ?x wdt:{prop} ?id }} LIMIT 100000 OFFSET {off}")
        for r in rows: out[key][r["id"]["value"]] = r["x"]["value"].rsplit("/", 1)[1]
        print(key, off, len(rows), flush=True)
        if len(rows) < 100000: break
        off += 100000
json.dump(out, open("data/raw/tm_ids.json", "w"))
print({k: len(v) for k, v in out.items()})
