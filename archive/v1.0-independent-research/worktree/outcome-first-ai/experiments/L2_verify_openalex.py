import json, time, urllib.parse, urllib.request, difflib, os
REFS = [l.strip() for l in open("literature/ref_titles.txt") if l.strip()]
def q(title):
    url="https://api.openalex.org/works?"+urllib.parse.urlencode(
        {"search":title,"per_page":3,
         "select":"title,publication_year,doi,type,cited_by_count,primary_location"})
    req=urllib.request.Request(url,headers={"User-Agent":"outcome-first-ai/1.0 (mailto:research@example.org)"})
    for a in range(4):
        try:
            with urllib.request.urlopen(req,timeout=40) as r: return json.load(r)
        except Exception as e:
            if a==3: raise
            time.sleep(3*(2**a))
out=[]
for i,t in enumerate(REFS):
    rec={"query":t}
    try:
        d=q(t); items=d.get("results",[])
        best,bs=None,0.0
        for it in items:
            s=difflib.SequenceMatcher(None,(it.get("title") or "").lower(),t.lower()).ratio()
            if s>bs: bs,best=s,it
        if best:
            rec.update({"found_title":best.get("title"),"sim":round(bs,3),
                        "doi":best.get("doi"),"year":best.get("publication_year"),
                        "type":best.get("type"),"cites":best.get("cited_by_count"),
                        "venue":((best.get("primary_location") or {}).get("source") or {}).get("display_name"),
                        "verified":bs>=0.90 and bool(best.get("doi"))})
        else: rec["verified"]=False
    except Exception as e:
        rec["verified"]=False; rec["error"]=f"{type(e).__name__}: {str(e)[:120]}"
    out.append(rec); time.sleep(1.0)
    if i%10==0: print(i,flush=True)
json.dump(out,open("literature/openalex_verification.json","w"),indent=1)
print("verified",sum(1 for r in out if r.get("verified")),"/",len(out))
for r in out:
    if not r.get("verified"): print("UNV:",r["query"][:55],"|",r.get("found_title",""),r.get("sim"),r.get("error",""))
