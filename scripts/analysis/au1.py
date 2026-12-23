import json, re, sys, collections, statistics as st, csv
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade
P={}
for f in ["val/profiles.json","val/profiles2.json","val/t_profiles.json","s2_profiles.json","c_profiles.json","mech/profiles.json","mech/search.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P.setdefault(x["username"],x)
R=collections.defaultdict(dict); CAP=collections.defaultdict(str); LINK=collections.defaultdict(collections.Counter)
for f in ["val/reels.json","val/reels2.json","val/t_reels.json","val/c24_reels.json","s3_reels.json","c_reels.json","mech/reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if x.get("error") or not u: continue
        if x.get("videoPlayCount") and u in P: R[u][x["shortCode"]]=(x["timestamp"][:10],x["videoPlayCount"]); CAP[u]+=" "+(x.get("caption") or "")[:150]
        for t in (x.get("taggedUsers") or []): LINK[u][(t.get("username") or "").lower()]+=1
        for m in (x.get("mentions") or []): LINK[u][m.lower()]+=1
        for c in (x.get("coauthorProducers") or []): LINK[u][(c.get("username") or "").lower()]+=2
MACH=re.compile(r"diesel|mechanic|\bfitter\b|excavat|earthmov|earthwork|\bdigger|dozer|grader|plant (hire|operator|fitter)|heavy (plant|machinery|equipment|vehicle)|operator|civil|truck|machinery|undercarriage|hydraulic|mining|\bfifo\b|farm|tractor|header|harvest",re.I)
BIZ=re.compile(r"\bpty\b|\bltd\b|servic(e|ing)s?\b|repairs?\b|\bwe\b|\bour\b|quote|📞|\b0[2-478] ?\d{4} ?\d{4}\b|\b04\d\d ?\d{3} ?\d{3}\b|specialis|hire\b|\.com\.au|group\b|solutions|supplies|dealer|distributor|contractor",re.I)
ME=re.compile(r"\bi\b|\bi'm\b|\bim\b|\bmy\b|\bme\b|dad\b|mum\b|husband|wife|\bbloke\b|\bgirl\b|living|life\b|apprentice|operator\b|fitter\b|farmer\b|ugc|creator|collab|ambassador",re.I)
rows=[]
for u,r in R.items():
    x=P[u]; f=x.get("followersCount") or 0; v=[a for _,a in sorted(r.values())[-12:]]
    if len(v)<6 or not (0<f<=60000): continue
    bio=(x.get("biography") or ""); text=f"{bio} {x.get('fullName') or ''} {u}"
    posts=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]
    g,_=au_grade(bio,x.get("externalUrl"),[q.get("locationName") for q in posts])
    if g not in ("confirmed","likely"): continue
    typ=int(st.median(v)); big=sum(a>=40000 for a in v)
    mach=len(MACH.findall(text))*2+min(len(MACH.findall(CAP[u])),6)
    person=(len(ME.findall(text))>len(BIZ.findall(text))) and not (x.get("isBusinessAccount") and len(BIZ.findall(text))>=1)
    label="Steady" if typ>=f and big>=2 else "Near steady" if (typ>=f*0.5 and big>=1) or big>=2 else "Other"
    rows.append(dict(handle=u,label=label,person_led=person,machinery_score=mach,followers=f,typical_reel=typ,typical_vs_followers=round(typ/f,2),reels_over_40k=big,reels_seen=len(v),best=max(v),australia=g,bio=bio.replace("\n"," ")[:110]))
print("Australian accounts with reel data:",len(rows),"| person-led:",sum(r["person_led"] for r in rows),"| person-led + machinery:",sum(r["person_led"] and r["machinery_score"]>=3 for r in rows))
sel=[r for r in rows if r["person_led"] and r["machinery_score"]>=3 and r["label"]!="Other"]
sel.sort(key=lambda r:({"Steady":0,"Near steady":1}[r["label"]],-r["typical_reel"]))
for r in sel: print(f"{r['handle']:<28} {r['label']:<11} f={r['followers']:>6} typ={r['typical_reel']:>7} x{r['typical_vs_followers']:<5} 40k={r['reels_over_40k']}/{r['reels_seen']:<2} best={r['best']:>8} m={r['machinery_score']:>2} | {r['bio'][:70]}")
rows.sort(key=lambda r:(not r["person_led"],{"Steady":0,"Near steady":1,"Other":2}[r["label"]],-r["machinery_score"],-r["typical_reel"]))
w=csv.DictWriter(open("/home/user/arb-discovery/australia-all-accounts.csv","w",newline=""),list(rows[0])); w.writeheader(); w.writerows(rows)
# free leads from the selected seeds
seeds={r["handle"] for r in sel}|{"ellittlefitter","heavydiesel.mum","diesel.n.sparks","lawto_diggin","dieselanddirtdownunder","andrew.rooke.1"}
lead=collections.Counter(); via=collections.defaultdict(set)
for s in seeds:
    for h,n in LINK[s].items():
        if h and h not in P and h!=s: lead[h]+=1; via[h].add(s)
print("\nseeds",len(seeds),"| unscreened accounts they tag or co-post with:",len(lead))
for h,n in lead.most_common(45): print(f"  {h:<30} tagged by {n}: {', '.join(sorted(via[h]))[:80]}")
json.dump({h:sorted(via[h]) for h in lead},open("mech/leads.json","w"))
