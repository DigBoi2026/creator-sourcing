import json, collections, statistics as st, datetime as dt, re, glob, sys, csv
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json","db/profile.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P[x["username"]]=x if f=="db/profile.json" else P.get(x["username"],x)
R=collections.defaultdict(dict)
for f in glob.glob("val/*reels*.json")+glob.glob("mech/*reels*.json")+["s3_reels.json","c_reels.json","db/reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if not x.get("error") and x.get("videoPlayCount") and u in P: R[u][x["shortCode"]]=x
T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
MACH=re.compile(r"komatsu|caterpillar|\bcat\b|hitachi|jcb|kobelco|volvo|liebherr|excavator|digger|dozer|grader|loader|undercarriage|\btracks?\b|roller|sprocket|fitter|hydraulic|engine|gearbox|rebuild|strip|refit|servic|repair|diesel|mechanic|machin|tractor|truck",re.I)
ME=re.compile(r"\bwith me\b|\bi\b|\bi'm\b|\bim\b|\bmy\b|\bme\b",re.I)
rows=[]
for u,r in R.items():
    x=P[u]; f=x.get("followersCount") or 0; posts=x.get("postsCount") or 0
    rr=sorted(r.values(),key=T)
    if len(rr)<8 or f<=0: continue
    lp=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]
    g=au_grade(x.get("biography"),x.get("externalUrl"),[q.get("locationName") for q in lp])[0] if u!="diggerblondie" else "uk"
    v=[a["videoPlayCount"] for a in rr if not a.get("isPinned")] or [a["videoPlayCount"] for a in rr]
    days=max((T(rr[-1])-T(rr[0])).days,1); cad=len(rr)/days*7
    ht=collections.Counter(h.lower() for a in rr for h in (a.get("hashtags") or [])); top=(ht.most_common(1)[0][1]/len(rr)) if ht else 0
    orig=sum(1 for a in rr if (a.get("musicInfo") or {}).get("uses_original_audio"))/len(rr)
    dur=st.median([a.get("videoDuration") or 0 for a in rr])
    text=lambda a: (a.get("caption") or "")+" "+" ".join(a.get("hashtags") or [])
    mach=sum(1 for a in rr if MACH.search(text(a)))/len(rr); me=sum(1 for a in rr if ME.search(a.get("caption") or ""))/len(rr)
    typ=st.median(v)
    feat=dict(new_fast=(posts and posts<=300 and f/max(posts,1)>=100), cadence=cad>=2.5, focus=top>=0.5, original=orig>=0.8, length=25<=dur<=110, reach=typ>=0.8*f, machinery=mach>=0.5, firstperson=me>=0.3)
    rows.append(dict(handle=u,match=sum(feat.values()),followers=f,posts=posts,followers_per_post=round(f/max(posts,1)),reels_per_week=round(cad,1),top_hashtag_share=round(top,2),original_audio=round(orig,2),median_secs=int(dur),typical_reel=int(typ),typical_vs_followers=round(typ/f,2),machinery_share=round(mach,2),first_person_share=round(me,2),australia=g,missing=",".join(k for k,b in feat.items() if not b),bio=(x.get("biography") or "").replace("\n"," ")[:80]))
db=[r for r in rows if r["handle"]=="diggerblondie"][0]; print("diggerblondie:",{k:db[k] for k in db if k not in("bio",)})
au=[r for r in rows if r["australia"] in("confirmed","likely") and r["followers"]<=80000]
print("\nAustralian accounts scored:",len(au),"| match distribution:",dict(sorted(collections.Counter(r["match"] for r in au).items())))
for k in ("new_fast","cadence","focus","original","length","reach","machinery","firstperson"): print(f"   pass rate {k:<11}: {sum(1 for r in au if k not in r['missing'].split(','))/len(au):.0%}")
au.sort(key=lambda r:(-r["match"],-r["machinery_share"],-r["typical_vs_followers"]))
for r in au[:22]: print(f"{r['match']}/8 {r['handle']:<27} f={r['followers']:>6} posts={r['posts']:>4} f/post={r['followers_per_post']:>4} {r['reels_per_week']:>4}/wk typ={r['typical_reel']:>6} x{r['typical_vs_followers']:<5} mach={r['machinery_share']:.0%} missing: {r['missing'][:38]:<38}| {r['bio'][:45]}")
w=csv.DictWriter(open("/home/user/arb-discovery/diggerblondie-lookalikes.csv","w",newline=""),list(rows[0])); w.writeheader(); w.writerows([db]+au)
# profile-only screen across every profile: new and fast-growing
nf=[]
for u,x in P.items():
    f=x.get("followersCount") or 0; posts=x.get("postsCount") or 0
    if 2000<=f<=80000 and 0<posts<=150 and f/posts>=150:
        lp=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]; g=au_grade(x.get("biography"),x.get("externalUrl"),[q.get("locationName") for q in lp])[0]
        if g in("confirmed","likely"): nf.append((round(f/posts),u,f,posts,u in R,(x.get("biography") or "").replace("\n"," ")[:60]))
print("\nAustralian profiles that look new and fast-growing (150+ followers per post, under 150 posts):",len(nf))
for n in sorted(nf,reverse=True)[:15]: print(f"   {n[1]:<28} f={n[2]:>6} posts={n[3]:>3} f/post={n[0]:>5} reels_in_hand={int(n[4])} | {n[5]}")
