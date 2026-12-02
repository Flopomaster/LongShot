"""Build a day's 7 questions (3 classic, 3 twist, 1 brain), all from different kinds."""
import random, sys, json
sys.path.insert(0, "scripts")
import questions as Q

MIX = {1: 3, 2: 3, 3: 1}

def make_day(seed, avoid=()):
    """avoid: question texts already used on other days (no repeats)"""
    rng = random.Random(seed)
    picked, kinds = [], set()
    need = dict(MIX)
    for _ in range(80):  # several rounds of candidates until the mix is full
        cands = Q.gen(rng); rng.shuffle(cands)
        for q in cands:
            if q["kind"] in kinds or q["text"] in avoid: continue
            Q.analyse(q)
            if not q["ok"] or need.get(q["level"], 0) <= 0: continue
            picked.append(q); kinds.add(q["kind"]); need[q["level"]] -= 1
        if not any(need.values()): break
    return sorted(picked, key=lambda q: q["level"])

def examples(q):
    """one real answer per tier, most famous first"""
    out = {}
    for p, t in zip(q["pool"], q["tiers"]):
        if t not in out: out[t] = p["name"]
    return out

if __name__ == "__main__":
    days = []
    for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 3):
        day = make_day(1000 + seed)
        days.append([{"text": q["text"], "level": q["level"], "kind": q["kind"], "answers": q["size"],
                      "examples": {Q.TIER_NAMES[t]: n for t, n in sorted(examples(q).items())}} for q in day])
    json.dump(days, open("data/sample_days.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i, d in enumerate(days):
        print(f"\n=== DAY {i+1} ===")
        for q in d:
            print(f"{'🟢🟡🔴'[q['level']-1]} {q['text']}  ({q['answers']} answers)")
            print("    " + " | ".join(f"{k}: {v}" for k, v in q["examples"].items()))
