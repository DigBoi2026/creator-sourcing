import json, collections, statistics as st, datetime as dt, re, glob, sys, csv
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade, node_score
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json","ev/profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P[x["username"]]=x
R=collections.defaultdict(dict); COM=collections.defaultdict(set)
for f in glob.glob("val/*reels*.json")+glob.glob("mech/*reels*.json")+["s3_reels.json","c_reels.json","ev/reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if x.get("error") or not x.get("videoPlayCount") or u not in P: continue
        R[u].setdefault(x["shortCode"],x)
        COM[u]|={(c.get("ownerUsername") or "").lower() for c in (x.get("latestComments") or [])}-{"",u.lower()}
book=json.load(open("/home/user/arb-discovery/state/commenters.json"))
now=dt.datetime(2026,12,18,tzinfo=dt.timezone.utc); T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
BIZ=re.compile(r"\bpty\b|\bltd\b|\bwe\b|\bour\b|quote|📞|\b0[2-478] ?\d{4} ?\d{4}\b|\b04\d\d ?\d{3} ?\d{3}\b|specialis|hire\b|group\b|solutions|supplies|dealer|distributor|platform|company|experts?\b|trusted|servicing|bookings?",re.I)
rows=[]
for u,r in R.items():
    x=P[u]; f=x.get("followersCount") or 0
    rr=sorted([a for a in r.values() if not a.get("isPinned")],key=T)[-12:]
    if len(rr)<6 or not (0<f<=80000): continue
    lp=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]; bio=(x.get("biography") or "")
    g=au_grade(bio,x.get("externalUrl"),[q.get("locationName") for q in lp]+[a.get("locationName") for a in rr])[0]
    if g not in("confirmed","likely"): continue
    v=[a["videoPlayCount"] for a in rr]; typ=int(st.median(v)); big=sum(a>=40000 for a in v); best=max(v)
    n30=sum(1 for a in r.values() if (now-T(a)).days<=30); wk=round(n30/30*7,1)
    recent=(now-T(rr[-1])).days<=45
    A = f<=15000 and big>=2 and best>=20*f
    B = typ>=10000 and typ>=0.5*f and wk>=2 and recent
    rows.append(dict(handle=u,set=("A+B" if A and B else "A" if A else "B" if B else ""),followers=f,typical_reel=typ,typical_vs_followers=round(typ/f,2),reels_over_40k=f"{big}/{len(v)}",best=best,best_vs_followers=round(best/f),posts_per_week=wk,
        comments_per_reel=int(st.median([a.get("commentsCount") or 0 for a in rr])),node_score=node_score(u.lower(),COM[u],book),looks_like_business=bool(BIZ.search(bio)),australia=g,bio=bio.replace("\n"," ")[:90]))
c=collections.Counter(r["set"] or "neither" for r in rows); print("Australian accounts with reel data:",len(rows),dict(c))
for s in ("A","A+B","B"):
    sel=sorted([r for r in rows if r["set"]==s],key=lambda r:(-r["best_vs_followers"] if s=="A" else -r["typical_reel"]))
    print(f"\n== {s}: {len(sel)} | businesses {sum(r['looks_like_business'] for r in sel)} | median followers {int(st.median([r['followers'] for r in sel])) if sel else 0}")
    for r in sel[:13]: print(f"  {r['handle']:<27} f={r['followers']:>6} typ={r['typical_reel']:>7} 40k={r['reels_over_40k']:<5} best x{r['best_vs_followers']:<5} {r['posts_per_week']:>4}/wk cmt={r['comments_per_reel']:>3} node={r['node_score']} {'BIZ' if r['looks_like_business'] else '   '} | {r['bio'][:48]}")
ref=[r for r in rows if r["handle"] in("ellittlefitter","roamin_in_a_ram","lawto_diggin","jadaminiformwork","mowlikeagirl","tradie.dad","heavydiesel.mum","mining.australia","steady_plumbers","demolition.dave.blasting","keenasmuscat")]
print("\nknown names:",[(r["handle"],r["set"] or "neither") for r in ref])
rows.sort(key=lambda r:({"A+B":0,"A":1,"B":2,"":3}[r["set"]],-r["typical_reel"]))
w=csv.DictWriter(open("/home/user/arb-discovery/two-sets.csv","w",newline=""),list(rows[0])); w.writeheader(); w.writerows(rows)
