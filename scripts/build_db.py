"""Merge raw Wikidata downloads into one clean player database: data/players.json"""
import glob, json, re, unicodedata
from collections import defaultdict

ent = json.load(open("data/raw/entities.json", encoding="utf-8"))
def label(q): return ent.get(q, {}).get("l", "")

NATIONAL_TEAM_TYPES = {"Q6979593", "Q1194951"}   # national association football team, national sports team
YOUTH = re.compile(r"under-\d|under \d|\bu-?\d\d\b|olympic|youth|amateur|\bb\b team|futsal|beach|women", re.I)

def pos_group(lbl):
    l = lbl.lower()
    if "goalkeeper" in l: return "GK"
    if "back" in l or "defender" in l or "sweeper" in l or "libero" in l: return "DF"
    if "midfield" in l or "playmaker" in l: return "MF"
    if "forward" in l or "striker" in l or "winger" in l or "attack" in l: return "FW"
    return None

def year(s):
    m = re.match(r"-?(\d{4})", s or "")
    return int(m.group(1)) if m else None

def plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))

players = {}
for f in glob.glob("data/raw/by_country/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    for r in d["basic"]:
        p = players.setdefault(r["p"], {"id": r["p"], "name": "", "fame": 0, "born": None, "died": None,
                                         "nat": set(), "pos": set(), "clubs": {}, "nteams": set()})
        if r.get("name"): p["name"] = r["name"]
        p["fame"] = max(p["fame"], int(r["sl"]))
        p["born"] = p["born"] or year(r.get("birth"))
        p["died"] = p["died"] or year(r.get("death"))
    for r in d["citiz"]:
        if r["p"] in players: players[r["p"]]["nat"].add(r["c"])
    for r in d["pos"]:
        if r["p"] in players:
            g = pos_group(label(r["pos"]))
            if g: players[r["p"]]["pos"].add(g)
    for r in d["teams"]:
        p = players.get(r["p"])
        if not p: continue
        t = r["t"]; e = ent.get(t, {})
        tl = e.get("l", "")
        is_nat = bool(set(e.get("type", [])) & NATIONAL_TEAM_TYPES) or "national" in tl.lower()
        if is_nat:
            if tl and not YOUTH.search(tl) and e.get("country"):
                p["nteams"].update(e["country"])
            continue
        if not tl or YOUTH.search(tl): continue
        c = p["clubs"].setdefault(t, [None, None])
        s, en = year(r.get("s")), year(r.get("e"))
        if s and (c[0] is None or s < c[0]): c[0] = s
        if en and (c[1] is None or en > c[1]): c[1] = en

NOT_MALE = set(json.load(open("data/raw/not_male.json")))   # men's football only (Yahel's decision)
WOMEN_TEAM = re.compile(r"women|ladies|femin|frauen|femen|damen|kvinner|dames", re.I)
# teams that are not men's association football (Wikidata sometimes mixes sports)
NOT_FOOTBALL = {"Q10517054", "Q13027888", "Q4498974", "Q13393265", "Q17156793", "Q17376093", "Q43009164", "Q14645593", "Q15221215",
                "Q28140340", "Q16632355", "Q2412834"}  # handball, baseball, ice hockey, basketball, American football, cricket, rugby, women's, futsal, reserve
def is_mens_football(t):
    types = set(ent.get(t, {}).get("type", []))
    return not (types & NOT_FOOTBALL) and not WOMEN_TEAM.search(label(t))
for p in players.values():
    p["clubs"] = {t: v for t, v in p["clubs"].items() if is_mens_football(t)}

out, skipped = [], 0
for p in players.values():
    if p["id"] in NOT_MALE or not p["name"] or re.match(r"^Q\d+$", p["name"]) or not p["clubs"]:
        skipped += 1; continue
    name = re.sub(r"\s*\(.*?\)\s*", " ", p["name"]).strip()
    parts = name.split()
    out.append({
        "id": p["id"], "name": name, "plain": plain(name).lower(),
        "surname": plain(parts[-1]) if parts else "",
        "fame": p["fame"], "born": p["born"], "died": p["died"],
        "nat": sorted(p["nat"]), "pos": sorted(p["pos"]), "nteams": sorted(p["nteams"]),
        "clubs": [[t, s, e] for t, (s, e) in p["clubs"].items()],
    })
out.sort(key=lambda x: -x["fame"])
json.dump(out, open("data/players.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# Club info table used by the question engine
club_ids = {c[0] for p in out for c in p["clubs"]}
clubs = {t: {"name": label(t), "country": ent[t]["country"][:1], "league": ent[t]["league"][:1]} for t in club_ids if t in ent}
json.dump(clubs, open("data/clubs.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
names = {q: e["l"] for q, e in ent.items() if e.get("l")}
json.dump(names, open("data/names.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"players kept: {len(out)}  skipped (no name / no clubs): {skipped}  clubs: {len(clubs)}")

# labels fetched separately (leagues/countries whose English label was missing at first)
import os
if os.path.exists("data/raw/extra_names.json"):
    names.update(json.load(open("data/raw/extra_names.json", encoding="utf-8")))
    json.dump(names, open("data/names.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
