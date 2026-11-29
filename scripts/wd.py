import truststore; truststore.inject_into_ssl()
import requests, sys, time
URL="https://query.wikidata.org/sparql"
H={"User-Agent":"LongShotGameDataBot/0.1 (personal hobby project)","Accept":"application/sparql-results+json"}
def q(query, tries=4):
    for i in range(tries):
        try:
            r=requests.post(URL,data={"query":query},headers=H,timeout=90)
            if r.status_code==200: import json as _j; return _j.loads(r.text, strict=False)["results"]["bindings"]
            print("status",r.status_code,r.text[:200],file=sys.stderr)
        except Exception as e: print("err",e,file=sys.stderr)
        time.sleep(5*(i+1))
    raise RuntimeError("failed")
if __name__=="__main__":
    print(q("SELECT (COUNT(*) AS ?c) WHERE { ?p wdt:P106 wd:Q937857 . }"))
