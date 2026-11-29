# Long Shot — Question types (approved by Yahel, 2026-11-29)

All game text is in English.

## 🟢 Classic
- A {nationality} player — "A French player"
- A player who played for {club} — "A player who played for Juventus"
- A {nationality} {position} — "A German goalkeeper"
- A player who played in {league} — "A player who played in Serie A"
- A player who played for {country}'s national team
- A player whose surname starts with {letter}  (moved down from 🟡)

## 🟡 Twist
- A player who played for both {club A} and {club B}
- A player who played in {league A} and {league B}
- A player whose surname is exactly {n} letters
- A {position} who played for {club} — "A defender who played for Ajax"
- A {position} from {continent} — "A striker from Africa"  (moved up from 🟢)
- A player who played in leagues of 3+ different countries  (moved down from 🔴)
- A player born after {year} who plays / played in {country/league}
  - Wording MUST say clearly "currently plays" vs "played" (ever).
  - Difficulty is DYNAMIC: famous country/league + recent years → 🟡;
    niche country/league or older era → 🔴.

## 🔴 Brain
- A {nationality} player who played in {country} — "A Dutch player who played in Italy"  (moved up from 🟡)
- A player whose surname ends in {suffix} — "-ez"  (moved up from 🟡)
- A journeyman: played for 6+ clubs  (Yahel: 10 was too many)
- A player whose career lasted 20+ years
- A player with two nationalities
- A {continent A} player who played in {continent B} — "A European player who played in Asia"
- A player who played for two rival clubs (Inter/Milan, Arsenal/Tottenham...)

## ➕ Added in round 2
- 🔴 A player who was a teammate of {star} at a club (same club, overlapping years)
- 🔴 A player who played for {club} in the {decade}  (Yahel: harder than suggested)
- 🟡 A player who played for a {city} club — London, Milan, Madrid, Buenos Aires...
- 🟢→🔴 A {nationality} player who played in {league} — level DYNAMIC by combination
  ("Brazilian in the Premier League" = 🟢; a rare combination goes up)
- 🟡/🔴 A player who played for {n}+ clubs in {league} — level by n
  (Yahel's example: 2 clubs = 🟡, 6 clubs = 🔴)
- 🟢 A {position} who played in {league} — "A goalkeeper who played in La Liga"
- 🟡 A player who played for {club} and a {league} club — "Ajax and a Premier League club"
- 🔴 A {position} who played in {league A} and {league B}
- 🟡 A {continent} player who played in {league} — "An African player who played in Ligue 1"

## ➕ Added in round 3 (more 🟢/🟡 because the daily mix uses them more)
- 🟢 A player who played for a club in {country} — "a club in Portugal" (club country, not nationality)
- 🟢 A {nationality} player who played for {club} — "An Argentine player who played for Real Madrid" (dynamic)
- 🟢 A {position} who played for {club} — "A forward who played for Barcelona" (big club 🟢, small club goes up)
- 🟢 A player currently playing in {league}
- 🟢 A foreign player who played in {league} — "A foreign player who played in the Eredivisie"
- 🟡 A player who played for {club} and the {country} national team — "Arsenal and France"
- 🟡 A {nationality} player whose surname starts with {letter} — "An Italian player whose surname starts with B"
- 🟡 A {position} whose surname starts with {letter} — "A goalkeeper whose surname starts with S"
- Removed in round 3: continent only ("A player from South America"), current squad of a club,
  league + surname length (Yahel: length alone is already enough for 🟡).

## Daily mix & scoring multiplier
- 7 questions: 3 🟢 + 3 🟡 + 1 🔴.
- Tier points (0/10/15/30/60/85/100) × level multiplier: 🟢 ×1, 🟡 ×1.5, 🔴 ×2.
- Max per question: 🟢 100, 🟡 150, 🔴 200. Max per day: 3×100 + 3×150 + 200 = 950.

## ❌ Removed in round 2
- Played in two specific countries ("Argentina and Brazil")
- Played for a club in a region (Scandinavia, Balkans...)
- Played for two different national teams (keep only "two nationalities")

## KEY PRINCIPLE: dynamic difficulty
Difficulty is NOT fixed per template. It depends on the parameters (which country, league, club, era, n).
Compute it from the answer pool: how many valid players there are and how famous they are.
Famous + many answers → 🟢. Niche combination / older era / bigger n → 🟡/🔴.

## ❌ Removed (Yahel didn't like)
- Born in a decade ("born in the 1980s")
- Goalkeeper taller than 1.95 m (height)
- One-club man
- First and last name start with the same letter
- Played in the 1990s and the 2010s
- Born on January 1st

## Takeaways about Yahel's taste
- Likes questions about football careers: clubs, leagues, countries, positions, national teams.
- Dislikes "trivia" not about football itself: birth dates, height, name initials.
- Name-letter questions are OK only in simple forms (first letter, length, ending).
- Difficulty should depend on how famous the pool of answers is, not only on the template.

## Scoring tiers
Air Kick (time ran out) 0 · Short Pass 10 · Through Ball 15 · Goal Kick 30 · Cross 60 · Rocket 85 · GOLAZO 100.
7 questions/day, 30 s each, multiplied by level (see "Daily mix & scoring multiplier"), max 950. Wrong answers just show a message; keep trying until time is up.

## ➕ Added in round 4 (Yahel's idea, 2026-11-29): managers and transfer fees
Managers (Wikidata: coach of sports team / head coach):
- A former player who became a manager (dynamic)
- {Nationality} player who became a manager (🟡+)
- A former player who later coached {club} (🟡/🔴)
- A player who played for {club} and later coached them (🔴)
- A former player who coached a national team (🟡)
Transfer fees (Transfermarkt via Kaggle, mostly since ~2010):
- A player transferred for €{40/60/80}M or more
- A player {club} paid €{X}M or more for
- A player {club} sold for €{X}M or more
- A player transferred for €{X}M or more in {year} (🔴)
Not added: transfers by route ("from Ajax to the Premier League").
