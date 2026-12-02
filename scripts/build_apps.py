"""How many games each player played in each league and for each club (Transfermarkt appearances, 2012 onwards).
Output: data/raw/apps.json {player_qid: {"lg": {league_qid: games}, "club": {club_qid: games}}}"""
import csv, gzip, json, sys
from collections import defaultdict, Counter
TM = json.load(open("data/raw/tm_ids.json")); TMC, TMP = TM["clubs"], TM["players"]
CL = json.load(open("data/clubs.json", encoding="utf-8"))
votes = defaultdict(Counter)   # Transfermarkt competition → Wikidata league (majority of its clubs)
for r in csv.DictReader(gzip.open("data/raw/tm/games.csv.gz", "rt", encoding="utf-8", errors="replace")):
    if r["competition_type"] == "domestic_league":
        for k in ("home_club_id", "away_club_id"):
            t = TMC.get(r[k])
            if t in CL and CL[t].get("league"): votes[r["competition_id"]][CL[t]["league"][0]] += 1
LEAGUE = {c: v.most_common(1)[0][0] for c, v in votes.items()}
out = defaultdict(lambda: {"lg": Counter(), "club": Counter()})
for r in csv.DictReader(gzip.open("data/raw/tm/appearances.csv.gz", "rt", encoding="utf-8", errors="replace")):
    p = TMP.get(r["player_id"])
    if not p: continue
    if r["competition_id"] in LEAGUE: out[p]["lg"][LEAGUE[r["competition_id"]]] += 1
    t = TMC.get(r["player_club_id"])
    if t: out[p]["club"][t] += 1
json.dump(out, open("data/raw/apps.json", "w"))
print(len(out), "players")
