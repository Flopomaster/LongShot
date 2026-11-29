"""All player names (normalized exactly like the game's norm()) so the game knows when a REAL player simply doesn't fit."""
import json, re, unicodedata, gzip
P = json.load(open("data/players.json", encoding="utf-8"))
def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower().replace("ø", "o").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
names = sorted({norm(p["name"]) for p in P} - {""})
txt = "\n".join(names)
open("design/names.txt", "wb").write(txt.encode("utf-8"))   # binary: no Windows \r\n
print(len(names), "names,", len(txt.encode()) // 1024, "KB,", len(gzip.compress(txt.encode())) // 1024, "KB gzipped")
