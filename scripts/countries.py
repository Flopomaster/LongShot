import json,sys; sys.path.insert(0,'scripts')
from wd import q
rows=q("""SELECT ?c (COUNT(?p) AS ?n) WHERE { ?p wdt:P106 wd:Q937857; wdt:P27 ?c . } GROUP BY ?c ORDER BY DESC(?n)""")
out=[{"qid":r["c"]["value"].rsplit('/',1)[1],"n":int(r["n"]["value"])} for r in rows]
json.dump(out,open("data/raw/countries.json","w",encoding="utf-8"))
print(len(out), sum(o["n"] for o in out)); print(out[:10])
