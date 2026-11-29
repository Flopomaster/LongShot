# Long Shot

Daily football quiz: name a player who fits the question. The rarer the player, the further the ball flies.

- `app/` — the installable web app (deployed to Vercel, root directory `app`, no build step)
- `design/` — prototypes (`game3d.html` is the source the app is built from)
- `scripts/` — data pipeline (Wikidata → `data/players.json`) and question engine
- `docs/` — game rules agreed so far

Rebuild the app after changes:
```
python scripts/export_day.py 2026-11-29 1
python scripts/export_names.py
python scripts/build_app.py
```
