"""Generate daily matches ahead of time for the web app.

usage: python scripts/export_days.py [start YYYY-MM-DD] [number of days]
writes
  app/players.txt          every player's display name, one per line (shared by all days, cached once)
  app/days/<date>.json     7 questions; answers stored compactly as indexes into players.txt, grouped by tier
  app/days/index.json      list of available dates
Match #1 is 2026-11-29. Questions never repeat inside the generated range.
"""
import json, os, sys, datetime, re, unicodedata
sys.path.insert(0, "scripts")
import questions as Q
from daily import make_day

FIRST = datetime.date(2026, 11, 29)
start = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else FIRST
count = int(sys.argv[2]) if len(sys.argv) > 2 else 60
MULT = {1: 1, 2: 1.5, 3: 2}
os.makedirs("app/days", exist_ok=True)

def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower().replace("ø", "o").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

# shared player list: one display name per distinct normalized name (most famous spelling wins: P is sorted by fame)
seen, names = set(), []
for p in Q.P:
    n = norm(p["name"])
    if n and n not in seen: seen.add(n); names.append(p["name"])
names.sort(key=norm)
index = {norm(n): i for i, n in enumerate(names)}
open("app/players.txt", "wb").write("\n".join(names).encode("utf-8"))
print("players.txt:", len(names), "names")

# nicknames (Wikidata aliases): "zlatan", "cr7", "kaka" → indexes into players.txt.  line format: alias<TAB>i,j
AL = json.load(open("data/raw/aliases.json", encoding="utf-8")) if os.path.exists("data/raw/aliases.json") else {}
alias = {}
for p in Q.P:
    i = index.get(norm(p["name"]))
    for a in AL.get(p["id"], []):
        na = norm(a)
        if len(na) >= 3 and na != norm(p["name"]) and len(na) <= 40: alias.setdefault(na, [])
        if na in alias and i not in alias[na]: alias[na].append(i)
alias = {a: v for a, v in alias.items() if len(v) <= 5}
open("app/aliases.txt", "wb").write("\n".join(f"{a}\t{','.join(map(str, v))}" for a, v in sorted(alias.items())).encode("utf-8"))
print("aliases.txt:", len(alias), "nicknames")

def pack(sorted_ids):
    """delta-encode ascending integers in base 36: '3a,1,f,...'"""
    out, prev = [], 0
    for x in sorted_ids:
        out.append(base36(x - prev)); prev = x
    return ",".join(out)
def base36(n):
    s = ""
    while True:
        n, r = divmod(n, 36); s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not n: return s

used = set()
idx_path = "app/days/index.json"
dates = json.load(open(idx_path)) if os.path.exists(idx_path) else []
for k in range(count):
    d = start + datetime.timedelta(days=k)
    number = (d - FIRST).days + 1
    day = make_day(int(d.strftime("%Y%m%d")), avoid=used)
    out = {"date": d.isoformat(), "number": number, "questions": []}
    for q in day:
        used.add(q["text"])
        by_tier = [[] for _ in range(6)]
        for p, t in zip(q["pool"], q["tiers"]):
            by_tier[t].append(index[norm(p["name"])])
        out["questions"].append({"text": q["text"], "level": q["level"], "mult": MULT[q["level"]],
                                 "tiers": [pack(sorted(set(ids))) for ids in by_tier]})
    path = f"app/days/{d.isoformat()}.json"
    open(path, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    if d.isoformat() not in dates: dates.append(d.isoformat())
    print(f"#{number} {d} {os.path.getsize(path)//1024}KB  " + " | ".join(f"{'🟢🟡🔴'[q['level']-1]} {q['text']}" for q in day), flush=True)
json.dump(sorted(dates), open(idx_path, "w"))
