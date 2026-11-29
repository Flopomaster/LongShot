"""Export one daily match for the game: 7 questions with every valid answer and its tier.

usage: python scripts/export_day.py [YYYY-MM-DD] [match number]
writes design/day.json
"""
import json, sys, datetime
sys.path.insert(0, "scripts")
import questions as Q
from daily import make_day

date = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
number = int(sys.argv[2]) if len(sys.argv) > 2 else 1
seed = int(date.replace("-", ""))
day = make_day(seed)
MULT = {1: 1, 2: 1.5, 3: 2}
out = {"date": date, "number": number, "questions": []}
for q in day:
    out["questions"].append({
        "text": q["text"], "level": q["level"], "mult": MULT[q["level"]],
        # [display name, tier 0..5]; most famous first
        "answers": [[p["name"], t] for p, t in zip(q["pool"], q["tiers"])],
    })
json.dump(out, open("design/day.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for q in out["questions"]:
    print(q["level"], len(q["answers"]), q["text"])
