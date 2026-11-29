"""Buzz layer: how many people viewed each player's English Wikipedia page in the last 12 months.
Captures players who are hot *now* (Nico Paz, Yamal...) that 'number of languages' underrates.

Step 1: English article titles from Wikidata (sitelinks). Step 2: yearly pageviews (Wikimedia REST API).
Resumable. Output: data/raw/buzz.json  {qid: views}
"""
import json, os, sys, time, urllib.parse, concurrent.futures as cf
sys.path.insert(0, "scripts")
import truststore; truststore.inject_into_ssl()
import requests
from wd import q

P = json.load(open("data/players.json", encoding="utf-8"))
# worth checking: anyone with some fame, plus young players (new stars have few languages yet)
want = [p["id"] for p in P if p["fame"] >= 8 or (p["fame"] >= 3 and (p["born"] or 0) >= 1999)]
print("players to check:", len(want), flush=True)

TF = "data/raw/en_titles.json"
titles = json.load(open(TF, encoding="utf-8")) if os.path.exists(TF) else {}
todo = [x for x in want if x not in titles]
for k in range(0, len(todo), 400):
    chunk = todo[k:k + 400]; vals = " ".join("wd:" + i for i in chunk)
    rows = q(f"""SELECT ?p ?t WHERE {{ VALUES ?p {{ {vals} }} ?a schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?t }}""")
    for i in chunk: titles[i] = ""
    for r in rows: titles[r["p"]["value"].rsplit("/", 1)[1]] = r["t"]["value"]
    if k % 4000 == 0:
        json.dump(titles, open(TF, "w", encoding="utf-8"), ensure_ascii=False); print("titles", len(titles), flush=True)
json.dump(titles, open(TF, "w", encoding="utf-8"), ensure_ascii=False)

BF = "data/raw/buzz.json"
buzz = json.load(open(BF)) if os.path.exists(BF) else {}
S = requests.Session(); S.headers["User-Agent"] = "LongShotGameDataBot/0.1 (personal hobby project)"
def views(item):
    qid, t = item
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
           + urllib.parse.quote(t.replace(" ", "_"), safe="") + "/monthly/2025110100/2026103100")
    for i in range(4):
        try:
            r = S.get(url, timeout=30)
            if r.status_code == 404: return qid, 0
            if r.status_code == 200: return qid, sum(x["views"] for x in r.json()["items"])
            time.sleep(2 * (i + 1))
        except Exception: time.sleep(2 * (i + 1))
    return qid, None
items = [(k, t) for k, t in titles.items() if t and k not in buzz]
print("pageview lookups:", len(items), flush=True)
done = 0
with cf.ThreadPoolExecutor(8) as ex:
    for qid, v in ex.map(views, items):
        if v is not None: buzz[qid] = v
        done += 1
        if done % 2000 == 0:
            json.dump(buzz, open(BF, "w")); print("views", done, flush=True)
json.dump(buzz, open(BF, "w"))
print("DONE", len(buzz))
