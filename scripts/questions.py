"""Long Shot question engine.

Builds questions from the templates in docs/question_types.md, finds every valid answer
in data/players.json, grades the question's difficulty from its answer pool, and scores
each answer's rarity (which tier the kick reaches).
"""
import json, random, re, unicodedata
from collections import defaultdict, Counter

P = json.load(open("data/players.json", encoding="utf-8"))
CL = json.load(open("data/clubs.json", encoding="utf-8"))
NM = json.load(open("data/names.json", encoding="utf-8"))
NM.update(json.load(open("data/raw/extra_names.json", encoding="utf-8")))
COACHED = json.load(open("data/raw/coached.json"))          # player id → teams he later coached (Wikidata)
FEES = json.load(open("data/raw/fees.json"))                # paid transfers (Transfermarkt), mostly since ~2010
CONT =json.load(open("data/continents.json", encoding="utf-8"))
nm = lambda q: NM.get(q, q)

CONTINENTS = {"Q46": "Europe", "Q48": "Asia", "Q15": "Africa", "Q49": "North America", "Q18": "South America", "Q538": "Oceania", "Q55643": "Oceania", "Q3960": "Oceania"}
ADJ = {"France": "French", "Germany": "German", "Italy": "Italian", "Spain": "Spanish", "England": "English", "United Kingdom": "British",
       "Brazil": "Brazilian", "Argentina": "Argentine", "Netherlands": "Dutch", "Kingdom of the Netherlands": "Dutch", "Portugal": "Portuguese",
       "Belgium": "Belgian", "Croatia": "Croatian", "Uruguay": "Uruguayan", "Colombia": "Colombian", "Mexico": "Mexican", "United States": "American",
       "United States of America": "American", "Japan": "Japanese", "South Korea": "South Korean", "Nigeria": "Nigerian", "Senegal": "Senegalese",
       "Cameroon": "Cameroonian", "Ivory Coast": "Ivorian", "Ghana": "Ghanaian", "Morocco": "Moroccan", "Egypt": "Egyptian", "Algeria": "Algerian",
       "Sweden": "Swedish", "Denmark": "Danish", "Kingdom of Denmark": "Danish", "Norway": "Norwegian", "Poland": "Polish", "Serbia": "Serbian",
       "Turkey": "Turkish", "Greece": "Greek", "Scotland": "Scottish", "Wales": "Welsh", "Ireland": "Irish", "Republic of Ireland": "Irish",
       "Austria": "Austrian", "Switzerland": "Swiss", "Czech Republic": "Czech", "Russia": "Russian", "Ukraine": "Ukrainian", "Chile": "Chilean",
       "Paraguay": "Paraguayan", "Peru": "Peruvian", "Ecuador": "Ecuadorian", "Australia": "Australian", "Israel": "Israeli", "Iran": "Iranian",
       "Hungary": "Hungarian", "Romania": "Romanian", "Bulgaria": "Bulgarian", "Slovakia": "Slovak", "Slovenia": "Slovenian", "Bosnia and Herzegovina": "Bosnian",
       "Iceland": "Icelandic", "Finland": "Finnish", "Canada": "Canadian", "Venezuela": "Venezuelan", "Tunisia": "Tunisian", "Mali": "Malian",
       "Guinea": "Guinean", "Saudi Arabia": "Saudi", "China": "Chinese", "People's Republic of China": "Chinese", "Costa Rica": "Costa Rican", "Jamaica": "Jamaican"}

POS_WORD = {"GK": "goalkeeper", "DF": "defender", "MF": "midfielder", "FW": "forward"}
RESERVE = re.compile(r"(\s(II|III|B|C)$)|\b(U-?\d\d|Under-\d\d|Reserves?|Youth|Atl[eè]tic|Castilla|Primavera|Academy|Amateurs?|Development)\b", re.I)

# Clean, familiar club names for question text
CLUB_NAMES = {"Real Madrid Club de Fútbol": "Real Madrid", "Club Atlético River Plate": "River Plate", "Clube de Regatas do Flamengo": "Flamengo",
    "Sociedade Esportiva Palmeiras": "Palmeiras", "Grêmio FBPA": "Grêmio", "Parma Calcio 1913": "Parma", "Udinese Calcio": "Udinese",
    "Fenerbahçe Istanbul": "Fenerbahçe", "Feyenoord Rotterdam": "Feyenoord", "Real Betis Balompié": "Real Betis", "Bayer 04 Leverkusen": "Bayer Leverkusen",
    "Olympique Lyonnais": "Lyon", "Olympique de Marseille": "Marseille", "Deportivo de A Coruña": "Deportivo La Coruña", "RCD Espanyol de Barcelona": "Espanyol",
    "RC Celta de Vigo": "Celta Vigo", "CR Vasco da Gama": "Vasco da Gama", "Galatasaray S.K.": "Galatasaray", "Beşiktaş J.K.": "Beşiktaş",
    "AS Roma": "Roma", "AS Monaco FC": "Monaco", "SS Lazio": "Lazio", "SSC Napoli": "Napoli", "ACF Fiorentina": "Fiorentina", "AFC Ajax": "Ajax",
    "S.L. Benfica": "Benfica", "Sporting CP": "Sporting CP", "Club Atlético Boca Juniors": "Boca Juniors", "FC Bayern Munich": "Bayern Munich",
    "Tottenham Hotspur F.C.": "Tottenham", "Wolverhampton Wanderers F.C.": "Wolves", "Atalanta BC": "Atalanta", "Hamburger SV": "Hamburg",
    "Paris Saint-Germain FC": "Paris Saint-Germain", "Lille OSC": "Lille", "FC Girondins de Bordeaux": "Bordeaux", "Celtic F.C.": "Celtic", "Rangers F.C.": "Rangers"}
def club_name(t):
    n = CL[t]["name"]
    if n in CLUB_NAMES: return CLUB_NAMES[n]
    n = re.sub(r"\s+(F\.C\.|FC|CF|CFC|A\.F\.C\.|S\.C\.|SC|J\.K\.|S\.K\.|BC)$", "", n)
    n = re.sub(r"^(FC|AFC|ACF|SSC|CF|RCD|RC|SC|U\.C\.)\s+", "", n)
    return n.strip()

# Curated top leagues: (Wikidata id, how it reads after "in")
LEAGUES = [("Q9448", "the Premier League"), ("Q324867", "La Liga"), ("Q15804", "Serie A"), ("Q82595", "the Bundesliga"), ("Q13394", "Ligue 1"),
    ("Q167541", "the Eredivisie"), ("Q182994", "the Primeira Liga"), ("Q485568", "the Süper Lig"), ("Q18543", "MLS"), ("Q206813", "the Brazilian Série A"),
    ("Q223170", "the Argentine Primera División"), ("Q14377162", "the Scottish Premiership"), ("Q255633", "the Saudi Pro League"), ("Q276445", "the J1 League"),
    ("Q216022", "the Belgian Pro League"), ("Q764690", "Liga MX"), ("Q182165", "the Russian Premier League"), ("Q477309", "the Israeli Premier League")]
LNAME = dict(LEAGUES)
def lg(l): return LNAME.get(l, "the " + NM.get(l, l))
def an(word): return ("An " if word[:1].upper() in "AEIOU" and not word.startswith("Euro") else "A ") + word

def plain(s): return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
def letters(s): return re.sub(r"[^A-Za-z]", "", plain(s))

# ---------------- per-player facts ----------------
def cont_of(country):
    """football continent of a country: countries on two continents (Russia, Turkey...) count as Europe, like in UEFA"""
    cs = [CONTINENTS.get(x) for x in CONT.get(country, [])]
    cs = [c for c in cs if c]
    return "Europe" if "Europe" in cs else (cs[0] if cs else None)
def club_country(t): c = CL.get(t, {}).get("country"); return c[0] if c else None

# Season-by-season league membership (Wikidata). Leagues with a full history (Premier League, La Liga, Serie A,
# Bundesliga, Ligue 1) use only the history; for leagues with partial history we also accept "the club is in it today".
LSEASONS = {l: {c: set(ys) for c, ys in d.items()} for l, d in json.load(open("data/raw/league_seasons.json")).items()}
# + Transfermarkt match data: every league game since 2012 (31 leagues) → which club played in which league each season
import csv as _csv, gzip as _gz
TMID = json.load(open("data/raw/tm_ids.json"))          # Transfermarkt id → Wikidata id (clubs P7223, players P2446)
TM_CLUB, TM_PLAYER = TMID["clubs"], TMID["players"]
_votes = defaultdict(Counter)
_games = []
for r in _csv.DictReader(_gz.open("data/raw/tm/games.csv.gz", "rt", encoding="utf-8", errors="replace")):
    if r["competition_type"] != "domestic_league": continue
    for k in ("home_club_id", "away_club_id"):
        t = TM_CLUB.get(r[k])
        if t in CL:
            _games.append((r["competition_id"], t, int(r["season"])))
            if CL[t].get("league"): _votes[r["competition_id"]][CL[t]["league"][0]] += 1
TM_LEAGUE = {c: v.most_common(1)[0][0] for c, v in _votes.items()}   # e.g. IT1 → Serie A (Q15804)
for c, t, y in _games:
    LSEASONS.setdefault(TM_LEAGUE[c], {}).setdefault(t, set()).add(y)
FULL_HISTORY = {l for l, d in LSEASONS.items() if len({y for ys in d.values() for y in ys}) >= 30}
def leagues_played(main):
    out = set()
    for t, s, e in main:
        cur = (CL.get(t, {}).get("league") or [None])[0]
        if cur and (cur not in FULL_HISTORY or (e or 2026) >= 2025): out.add(cur)   # recent seasons may be missing from the history
        if not s:
            if cur: out.add(cur)
            continue
        end = e or (2026 if s >= 2015 else s + 1)
        for l, clubs in LSEASONS.items():
            ys = clubs.get(t)
            if ys and any(s - 1 <= y <= end for y in ys): out.add(l)   # s-1: a season that starts in Aug counts for a January signing
    return out
def club_league(t): c = CL.get(t, {}).get("league"); return c[0] if c else None
# ---- Transfermarkt layer (Kaggle davidcariboo/player-scores, updated weekly) ----
# 1. careers: every transfer since ~2000 fills clubs that Wikidata is missing
# 2. "today": market value + how big the player's current club is. Wikipedia language count favours veterans;
#    young stars (Nico Paz, Yildiz) are household names long before they get 50 languages.
#    Yahel's rule: a player at a club in the league NOW is an obvious answer, unless he is an unknown player at a small club.
def _n(s): return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()).strip()
def _f(x):
    try: return float(x or 0)
    except ValueError: return 0.0
TMROW, TMROW_NAME, SQUAD = {}, {}, Counter()
for r in _csv.DictReader(open("data/raw/tm/players.csv", encoding="utf-8")):
    r["value"] = max(_f(r["market_value_in_eur"]), 0.8 * _f(r["highest_market_value_in_eur"]))
    r["active"] = int(_f(r["last_season"])) >= 2025
    if r["active"]: SQUAD[r["current_club_id"]] += _f(r["market_value_in_eur"])
    q = TM_PLAYER.get(r["player_id"])
    if q: TMROW[q] = r
    else: TMROW_NAME[(_n(r["name"]), (r["date_of_birth"] or "")[:4])] = r
NO_CLUB = {"515", "123", "75", "2113"}        # without club / retired / unknown / career break
MOVES = defaultdict(list)
for r in _csv.DictReader(open("data/raw/tm/transfers.csv", encoding="utf-8")):
    if r["transfer_date"][:4] <= "2026": MOVES[r["player_id"]].append((r["transfer_date"], r["from_club_id"], r["to_club_id"]))
def tm_stints(r):
    """[(club qid, start year, end year)] from a player's transfers; end None = still there"""
    mv = sorted(MOVES.get(r["player_id"], []))
    if not mv: return []
    out = [(mv[0][1], None, int(mv[0][0][:4]))]
    for i, (d, _, to) in enumerate(mv):
        end = int(mv[i + 1][0][:4]) if i + 1 < len(mv) else (None if r["active"] else int(_f(r["last_season"])) + 1)
        out.append((to, int(d[:4]), end))
    if r["active"] and r["current_club_id"] != mv[-1][2]: out.append((r["current_club_id"], int(mv[-1][0][:4]), None))
    return [(TM_CLUB[c], s, e) for c, s, e in out if c not in NO_CLUB and TM_CLUB.get(c) in CL and not RESERVE.search(CL[TM_CLUB[c]]["name"])]
MV_CUTS = [(50e6, 75), (25e6, 65), (12e6, 50), (6e6, 42), (3e6, 30)]   # value → fame it is worth
def mv_fame(v): return next((f for c, f in MV_CUTS if v >= c), 0)
def club_floor(squad, v):
    """fame floor for a player at his current club, by the club's squad value"""
    if squad >= 500e6: return 72 if v >= 10e6 else 58      # Juventus, Inter, Milan, Real, City...
    if squad >= 200e6: return 58 if v >= 8e6 else 42       # Roma, Lazio, Atalanta, Napoli level
    if squad >= 80e6: return 42 if v >= 4e6 else 0
    return 0
TM_FILLED = 0

for p in P:
    r = TMROW.get(p["id"]) or TMROW_NAME.get((_n(p["name"]), str(p["born"] or "")))
    p["mv"] = r["value"] if r else 0
    p["fame0"] = p["fame"]                      # Wikipedia languages only (kept for reference)
    # football fame: someone famous for something else (Niels Bohr, physicist and amateur keeper) shouldn't count as a household football name
    if not p["nteams"] and len(p["clubs"]) < 3: p["fame"] = min(p["fame"], 15)
    p["fame"] = max(p["fame"], mv_fame(p["mv"]))
    p["cur_club"] = None
    if r:
        have = {c[0]: c for c in p["clubs"]}
        for t, s, e in tm_stints(r):
            if t not in have: p["clubs"].append([t, s, e]); have[t] = p["clubs"][-1]; TM_FILLED += 1
            elif not have[t][1] and s: have[t][1], have[t][2] = s, e
        if r["active"] and TM_CLUB.get(r["current_club_id"]) in CL:
            p["cur_club"] = TM_CLUB[r["current_club_id"]]
            p["fame"] = max(p["fame"], club_floor(SQUAD[r["current_club_id"]], _f(r["market_value_in_eur"])))
    p["main"] =[c for c in p["clubs"] if c[0] in CL and not RESERVE.search(CL[c[0]]["name"])]
    p["clubset"] = {c[0] for c in p["main"]}
    p["cc"] = {club_country(c[0]) for c in p["main"]} - {None}
    p["lg"] = leagues_played(p["main"])
    p["cont"] = {cont_of(n) for n in p["nat"]} - {None}
    p["club_cont"] = {cont_of(cc) for cc in p["cc"]} - {None}
    yrs = [y for c in p["main"] for y in c[1:] if y]
    p["span"] = (max(yrs) - min(yrs)) if yrs else 0
    # era: players from long ago appear in many Wikipedias, but today's fans don't think of them first
    last = 2026 if p["cur_club"] else max(yrs) if yrs else ((p["born"] or 1968) + 32)
    p["last_year"] = last
    p["fame"] = round(p["fame"] * (1.0 if last >= 1995 else 0.85 if last >= 1980 else 0.7 if last >= 1965 else 0.55))
    p["current"] = [c[0] for c in p["main"] if c[1] and c[1] >= 2016 and not c[2]] if (p["born"] or 0) >= 1984 and not p["died"] else []
    newest = [c[0] for c in p["main"] if c[1] and c[1] >= 2026 and not c[2]]   # a 2026 move Wikidata already has (Transfermarkt file ends July 2026)
    if newest: p["current"] = newest
    elif p["cur_club"]: p["current"] = [p["cur_club"]]        # Transfermarkt knows today's club better than Wikidata
    elif p["id"] in TMROW: p["current"] = []                  # on Transfermarkt but not active any more (retired / no club)

P.sort(key=lambda p: -p["fame"])   # fame changed above (market value), keep "most famous first" order
byname = {}
for p in P:  # P is sorted by fame, so the most famous holder of a name wins
    byname.setdefault(p["plain"], p)

# coaching and transfer facts
byid = {p["id"]: p for p in P}
for p in P:
    p["coached"] = set(COACHED.get(p["id"], [])); p["fees"] = []
for f in FEES:
    p = byid.get(f["pid"])
    if p: p["fees"].append((f["from_club_name"], f["to_club_name"], f["transfer_fee"] / 1e6, int(str(f["transfer_date"])[:4])))
def is_nat_team(t): return "national" in nm(t).lower() and not re.search(r"under|u-?\d\d|olympic|youth|women", nm(t), re.I)
from collections import Counter
coach_fame = Counter(t for p in P if p["fame"] >= 20 for t in p["coached"])
COACHED_CLUBS = [t for t, n in coach_fame.most_common(200) if t in CL and n >= 8][:40]
fee_buy, fee_sell = Counter(), Counter()
for p in P:
    for a, b, m, y in p["fees"]:
        if m >= 15: fee_buy[b] += 1; fee_sell[a] += 1
BUYERS = [c for c, n in fee_buy.most_common(30) if n >= 12]
SELLERS = [c for c, n in fee_sell.most_common(30) if n >= 12]

# ---------------- catalogs of parameters ----------------
def top(counter, n): return [k for k, _ in sorted(counter.items(), key=lambda kv: -kv[1])[:n]]
famous = [p for p in P if p["fame"] >= 25]
club_fame = defaultdict(int); nat_fame = defaultdict(int); league_fame = defaultdict(int); cc_fame = defaultdict(int)
for p in famous:
    for t in p["clubset"]: club_fame[t] += 1
    for n in p["nat"]: nat_fame[n] += 1
    for l in p["lg"]: league_fame[l] += 1
    for c in p["cc"]: cc_fame[c] += 1
TOP_CLUBS = top(club_fame, 80)
TOP_NATS = [n for n in top(nat_fame, 60) if nm(n) in ADJ]
TOP_LEAGUES = [l for l, _ in LEAGUES if league_fame.get(l)]
TOP_CC = top(cc_fame, 30)
STARS = [p for p in P[:400] if len(p["main"]) >= 2][:60]
def cid(name):
    for t in TOP_CLUBS:
        if CL[t]["name"].lower().startswith(name.lower()): return t
RIVALS = [("Inter", "AC Milan"), ("Arsenal", "Tottenham"), ("Real Madrid", "FC Barcelona"), ("Celtic", "Rangers"), ("Liverpool", "Everton"),
          ("Manchester United", "Manchester City"), ("Boca Juniors", "River Plate"), ("Benfica", "Sporting"), ("Juventus", "Torino"), ("AS Roma", "Lazio"),
          ("Galatasaray", "Fenerbah"), ("Olympiacos", "Panathinaikos"), ("Ajax", "Feyenoord"), ("Borussia Dortmund", "Schalke"), ("Atlético", "Real Madrid")]

# ---------------- templates ----------------
def adj(n): return ADJ.get(nm(n), nm(n))
# Only the big football countries and leagues may appear as 🟢 Classic questions (Yahel: Greek league is not "easy")
BIG_COUNTRY_NAMES = {"France", "Germany", "Italy", "Spain", "England", "United Kingdom", "Brazil", "Argentina", "Portugal",
                     "Netherlands", "Kingdom of the Netherlands"}
BIG_LEAGUES = {"Q9448", "Q324867", "Q15804", "Q82595", "Q13394", "Q167541", "Q182994", "Q206813", "Q223170"}
def big_n(n): return 1 if nm(n) in BIG_COUNTRY_NAMES else 2
def big_l(l): return 1 if l in BIG_LEAGUES else 2
def big_c(t): return 1 if club_league(t) in BIG_LEAGUES or club_country(t) and nm(club_country(t)) in BIG_COUNTRY_NAMES else 2
COUNTRY_SHOW = {"United Kingdom": "the UK", "Kingdom of the Netherlands": "the Netherlands", "Netherlands": "the Netherlands",
                "United States of America": "the USA", "United States": "the USA", "People's Republic of China": "China", "Czech Republic": "the Czech Republic"}
def cname(n): return COUNTRY_SHOW.get(nm(n), nm(n))
def T(level_hint, text, pred, kind, ctx=()): return {"hint": level_hint, "text": text, "pred": pred, "kind": kind, "ctx": ctx}
L = lambda s: s  # readability
def gen(rng):
    c = rng.choice; out = []
    n = c(TOP_NATS); out.append(T(big_n(n), f"{an(adj(n))} player", lambda p, n=n: n in p["nat"], "nationality"))
    t = c(TOP_CLUBS); out.append(T(big_c(t), f"A player who played for {club_name(t)}", lambda p, t=t: t in p["clubset"], "club", [("club", t)]))
    n, pos = c(TOP_NATS[:25]), c(list(POS_WORD)); out.append(T(big_n(n), f"{an(adj(n))} {POS_WORD[pos]}", lambda p, n=n, pos=pos: n in p["nat"] and pos in p["pos"], "nat+pos"))
    l = c(TOP_LEAGUES); out.append(T(big_l(l), f"A player who played in {lg(l)}", lambda p, l=l: l in p["lg"], "league", [("lg", l)]))
    n = c(TOP_NATS[:30]); out.append(T(big_n(n), f"A player who played for the {cname(n).removeprefix('the ')} national team", lambda p, n=n: n in p["nteams"], "national team"))
    ch = c("ABCDEFGHKLMPRSTV"); out.append(T(1, f"A player whose surname starts with {ch}", lambda p, ch=ch: letters(p["surname"])[:1].upper() == ch, "first letter"))
    cc = c(TOP_CC); out.append(T(big_n(cc), f"A player who played for a club in {cname(cc)}", lambda p, cc=cc: cc in p["cc"], "club country"))
    n, t = c(TOP_NATS[:20]), c(TOP_CLUBS[:30]); out.append(T(max(big_n(n), big_c(t)), f"{an(adj(n))} player who played for {club_name(t)}", lambda p, n=n, t=t: n in p["nat"] and t in p["clubset"], "nat+club", [("club", t)]))
    pos, t = c(list(POS_WORD)), c(TOP_CLUBS[:30]); out.append(T(big_c(t), f"A {POS_WORD[pos]} who played for {club_name(t)}", lambda p, pos=pos, t=t: pos in p["pos"] and t in p["clubset"], "pos+club", [("club", t)]))
    l = c(TOP_LEAGUES[:12]); out.append(T(big_l(l), f"A player currently playing in {lg(l)}", lambda p, l=l: any(club_league(x) == l for x in p["current"]), "current league"))
    l = c(TOP_LEAGUES[:12]); lc = None
    for t in TOP_CLUBS:
        if club_league(t) == l: lc = club_country(t); break
    out.append(T(big_l(l), f"A foreign player who played in {lg(l)}", lambda p, l=l, lc=lc: l in p["lg"] and lc not in p["nat"], "foreign in league", [("lg", l)]))
    pos, l = c(list(POS_WORD)), c(TOP_LEAGUES[:12]); out.append(T(big_l(l), f"A {POS_WORD[pos]} who played in {lg(l)}", lambda p, pos=pos, l=l: pos in p["pos"] and l in p["lg"], "pos+league", [("lg", l)]))
    a, b = rng.sample(TOP_CLUBS[:40], 2); out.append(T(2, f"A player who played for both {club_name(a)} and {club_name(b)}", lambda p, a=a, b=b: a in p["clubset"] and b in p["clubset"], "two clubs", [("club", a), ("club", b)]))
    a, b = rng.sample(TOP_LEAGUES[:10], 2); out.append(T(2, f"A player who played in {lg(a)} and {lg(b)}", lambda p, a=a, b=b: a in p["lg"] and b in p["lg"], "two leagues", [("lg", a), ("lg", b)]))
    k = c([4, 5, 6]); out.append(T(2, f"A player whose surname is exactly {k} letters", lambda p, k=k: len(letters(p["surname"])) == k, "surname length"))
    pos, cont = c(list(POS_WORD)), c(["Africa", "South America", "Asia"]); out.append(T(2, f"A {POS_WORD[pos]} from {cont}", lambda p, pos=pos, cont=cont: pos in p["pos"] and cont in p["cont"], "pos+continent"))
    out.append(T(2, "A player who played in leagues of 3+ different countries", lambda p: len(p["cc"]) >= 3, "3 countries"))
    t, n = c(TOP_CLUBS[:30]), c(TOP_NATS[:20]); out.append(T(2, f"A player who played for {club_name(t)} and the {cname(n).removeprefix('the ')} national team", lambda p, t=t, n=n: t in p["clubset"] and n in p["nteams"], "club+national team"))
    n, ch = c(TOP_NATS[:15]), c("BCDGMPRS"); out.append(T(2, f"An {adj(n)} player whose surname starts with {ch}" if adj(n)[0] in "AEIOU" else f"A {adj(n)} player whose surname starts with {ch}", lambda p, n=n, ch=ch: n in p["nat"] and letters(p["surname"])[:1].upper() == ch, "nat+letter"))
    pos, ch = c(list(POS_WORD)), c("BCDGMPRS"); out.append(T(2, f"A {POS_WORD[pos]} whose surname starts with {ch}", lambda p, pos=pos, ch=ch: pos in p["pos"] and letters(p["surname"])[:1].upper() == ch, "pos+letter"))
    t, l = c(TOP_CLUBS[:40]), c(TOP_LEAGUES[:6]); out.append(T(2, f"A player who played for {club_name(t)} and a {lg(l).replace('the ','')} club", lambda p, t=t, l=l: t in p["clubset"] and any(club_league(x) == l and x != t for x in p["clubset"]), "club+league"))
    cont, l = c(["Africa", "South America", "Asia"]), c(TOP_LEAGUES[:10]); out.append(T(2, f"{'An' if cont[0] in 'AEIOU' else 'A'} {cont.replace('South America','South American').replace('Africa','African').replace('Asia','Asian')} player who played in {lg(l)}", lambda p, cont=cont, l=l: cont in p["cont"] and l in p["lg"], "continent+league", [("lg", l)]))
    n, cc = c(TOP_NATS[:20]), c(TOP_CC[:12]); out.append(T(3, f"{an(adj(n))} player who played in {cname(cc)}", lambda p, n=n, cc=cc: n in p["nat"] and cc in p["cc"] and cc != n, "nat+abroad"))
    suf = c(["ez", "ic", "son", "ini", "inho", "ov", "sen"]); out.append(T(3, f'A player whose surname ends in "-{suf}"', lambda p, suf=suf: letters(p["surname"]).lower().endswith(suf), "suffix"))
    out.append(T(3, "A journeyman: a player who played for 6+ clubs", lambda p: len(p["clubset"]) >= 6, "journeyman"))
    out.append(T(3, "A player whose career lasted 20+ years", lambda p: p["span"] >= 20, "long career"))
    out.append(T(3, "A player with two nationalities", lambda p: len(p["nat"]) >= 2, "two nationalities"))
    a, b = c([("Europe", "Asia"), ("South America", "Europe"), ("Africa", "Asia"), ("Europe", "North America")]); out.append(T(3, f"{an(a.replace('Europe','European').replace('South America','South American').replace('Africa','African'))} player who played in {b}", lambda p, a=a, b=b: a in p["cont"] and b in p["club_cont"], "continent abroad"))
    pr = c(RIVALS); a, b = cid(pr[0]), cid(pr[1])
    if a and b: out.append(T(3, f"A player who played for both {club_name(a)} and {club_name(b)} (rivals!)", lambda p, a=a, b=b: a in p["clubset"] and b in p["clubset"], "rivals"))
    s = c(STARS); out.append(T(3, f"A player who was a club teammate of {s['name']}", lambda p, s=s: p is not s and teammates(p, s), "teammate"))
    t, d = c(TOP_CLUBS[:30]), c([1970, 1980, 1990, 2000, 2010]); out.append(T(3, f"A player who played for {club_name(t)} in the {d}s", lambda p, t=t, d=d: any(x[0] == t and x[1] and x[1] < d + 10 and (x[2] or 2026) >= d for x in p["main"]), "club+decade"))
    l, k = c(TOP_LEAGUES[:6]), c([2, 3, 4]); out.append(T(2 if k == 2 else 3, f"A player who played for {k}+ clubs in {lg(l)}", lambda p, l=l, k=k: sum(1 for x in p["clubset"] if club_league(x) == l) >= k, "n clubs in league"))
    pos, a, b = c(list(POS_WORD)), *rng.sample(TOP_LEAGUES[:8], 2); out.append(T(3, f"A {POS_WORD[pos]} who played in {lg(a)} and {lg(b)}", lambda p, pos=pos, a=a, b=b: pos in p["pos"] and a in p["lg"] and b in p["lg"], "pos+two leagues", [("lg", a), ("lg", b)]))
    # ---- players who became managers (Wikidata) ----
    out.append(T(1, "A former player who became a manager", lambda p: bool(p["coached"]), "became manager"))
    n = c(TOP_NATS[:20]); out.append(T(max(2, big_n(n)), f"{an(adj(n))} player who became a manager", lambda p, n=n: n in p["nat"] and bool(p["coached"]), "nat manager"))
    if COACHED_CLUBS:
        t = c(COACHED_CLUBS); out.append(T(2, f"A former player who later coached {club_name(t)}", lambda p, t=t: t in p["coached"], "coached club"))
        t = c(COACHED_CLUBS); out.append(T(3, f"A player who played for {club_name(t)} and later coached them", lambda p, t=t: t in p["coached"] and t in p["clubset"], "played+coached"))
    out.append(T(2, "A former player who coached a national team", lambda p: any(is_nat_team(t) for t in p["coached"]), "coached national team"))
    # ---- transfer fees (Transfermarkt, mostly the last ~15 years) ----
    x = c([40, 60, 80]); out.append(T(1, f"A player transferred for €{x}M or more", lambda p, x=x: any(m >= x for _, _, m, _ in p["fees"]), "fee"))
    if BUYERS:
        b, x = c(BUYERS), c([15, 25, 40]); out.append(T(2, f"A player {b} paid €{x}M or more for", lambda p, b=b, x=x: any(t == b and m >= x for _, t, m, _ in p["fees"]), "bought for"))
    if SELLERS:
        s, x = c(SELLERS), c([10, 20, 30]); out.append(T(2, f"A player {s} sold for €{x}M or more", lambda p, s=s, x=x: any(f == s and m >= x for f, _, m, _ in p["fees"]), "sold for"))
    y, x = c(range(2012, 2026)), c([20, 30]); out.append(T(3, f"A player transferred for €{x}M or more in {y}", lambda p, y=y, x=x: any(yy == y and m >= x for _, _, m, yy in p["fees"]), "fee in year"))
    return out

def teammates(p, s):
    for a in s["main"]:
        for b in p["main"]:
            if a[0] == b[0] and a[1] and b[1] and a[1] <= (b[2] or 2026) and b[1] <= (a[2] or 2026): return True
    return False

# ---------------- difficulty + rarity ----------------
TIER_NAMES = ["Short Pass", "Through Ball", "Goal Kick", "Cross", "Rocket", "GOLAZO"]
# How well known a player is in absolute terms (Wikipedia language editions)
FAME_CUTS = [70, 58, 40, 26, 16]          # fame >= 70 → Short Pass ... fame < 16 → GOLAZO
# How deep into the pool you went: share of fans who would name someone MORE famous first
DEPTH_CUTS = [0.25, 0.5, 0.75, 0.9, 0.97]

# Appearances (Transfermarkt, 2012 onwards): in "played in Serie A" a 10-year regular is an obvious answer,
# someone with 3 games there is a rare one. Only for players whose whole career is inside the data (born 1992+)
# and leagues with the full 2012+ history.
APPS = json.load(open("data/raw/apps.json"))
_seasons = defaultdict(set)
for c, t, y in _games: _seasons[c].add(y)
COVERED = {TM_LEAGUE[c] for c, ys in _seasons.items() if len(ys) >= 10}
def apps_factor(g): return 1.0 if g >= 100 else 0.85 if g >= 40 else 0.7 if g >= 15 else 0.55
def q_fame(p, ctx):
    """how famous a player is AS AN ANSWER to this question"""
    a = APPS.get(p["id"])
    if not ctx or not a or (p["born"] or 0) < 1992: return p["fame"]
    f = 1.0
    for k, x in ctx:
        # there now (or joined after the data ends) → by Yahel's rule an obvious answer, whatever his games count
        if any((club_league(t) == x if k == "lg" else t == x) and (not e or (s or 0) >= 2025) for t, s, e in p["main"]): continue
        if k == "lg" and x in COVERED: f = min(f, apps_factor(a["lg"].get(x, 0)))
        if k == "club" and club_league(x) in COVERED: f = min(f, apps_factor(a["club"].get(x, 0)))
    return p["fame"] * f

def analyse(q):
    seen = set(); pool = []
    for p in P:
        if q["pred"](p) and p["plain"] not in seen:
            seen.add(p["plain"]); pool.append(p)      # P is sorted by fame
    qf = {id(p): q_fame(p, q.get("ctx")) for p in pool}
    pool.sort(key=lambda p: -qf[id(p)])
    q["pool"] = pool; q["size"] = len(pool)
    q["known"] = sum(1 for p in pool if p["fame"] >= 15)
    q["stars"] = sum(1 for p in pool if p["fame"] >= 40)
    # 🟢 needs plenty of real stars to pick from; 🟡 needs a decent number of known players
    pool_level = 1 if (q["known"] >= 150 and q["stars"] >= 40) else 2 if q["known"] >= 25 else 3
    q["level"] = max(q["hint"], pool_level)
    q["ok"] = q["size"] >= 25 and q["known"] >= 6
    w = [max(qf[id(p)], 1) ** 3 for p in pool]; tot = sum(w) or 1
    cum = 0; q["tiers"] = []
    for p, x in zip(pool, w):
        depth = cum / tot; cum += x
        d = next((i for i, c in enumerate(DEPTH_CUTS) if depth < c), 5)
        f = next((i for i, c in enumerate(FAME_CUTS) if qf[id(p)] >= c), 5)
        q["tiers"].append(min(d, f))
    return q
