import json, collections, statistics as st, datetime as dt, re, glob, sys, csv
sys.path.insert(0,"/home/user/creator-sourcing/scripts"); from discover import au_grade
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+glob.glob("setc/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json","ev/profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P[x["username"]]=x
R=collections.defaultdict(dict)
for f in glob.glob("val/*reels*.json")+glob.glob("mech/*reels*.json")+glob.glob("setc/*reels*.json")+["s3_reels.json","c_reels.json","ev/reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if not x.get("error") and x.get("videoPlayCount") and u in P and not x.get("isPinned"): R[u].setdefault(x["shortCode"],x)
g=json.load(open("setc/graph.json"))["by"]
now=dt.datetime(2026,12,23,tzinfo=dt.timezone.utc); T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
TRADE=re.compile(r"operator|fitter|mechanic|apprentice|tradie|chippy|carpent|sparky|electric|plumb|excavat|digger|dozer|grader|earthmov|earthwor|civil|diesel|mining|fifo|farm|truck|weld|boilermaker|builder|build|landscap|concret|formwork|fenc|roof|machin|hydraulic|engine|boring|quarry|arbor|tree|lawn|mow|construct|reno",re.I)
NOTAU={"hollzthebuilder","elijahsgotwood","amberhuijg","problemkopf","johnbg.11","gaetan_explore_","maximachts_","solrubleski","der.joeckel","estherheuvel","_aurumworks_","unalice.inusuale","peirong_roaming","dd__darynadigging"}
rows=[]
for u,r in R.items():
    x=P[u]; f=x.get("followersCount") or 0; posts=x.get("postsCount") or 0
    rr=sorted(r.values(),key=T)[-12:]
    if len(rr)<6 or not (0<f<=80000) or u.lower() in NOTAU: continue
    lp=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]; bio=(x.get("biography") or "")
    au=au_grade(bio,x.get("externalUrl"),[q.get("locationName") for q in lp]+[a.get("locationName") for a in rr])[0]
    if au not in("confirmed","likely"): continue
    v=[a["videoPlayCount"] for a in rr]; typ=int(st.median(v)); big=sum(a>=40000 for a in v); best=max(v)
    wk=round(sum(1 for a in r.values() if (now-T(a)).days<=30)/30*7,1); fresh=(now-T(rr[-1])).days<=45
    hits=sum(a>=40000 and a>=20*f for a in v)
    A=f<=15000 and big>=2 and best>=20*f
    B=typ>=10000 and typ>=0.5*f and wk>=2 and fresh
    wild=[]
    if not A and f<=25000:
        if best>=100000 and best>=50*f: wild.append("one very big reel")
        if hits==1 and wk>=2: wild.append("one hit, posts often")
        if 15000<f<=25000 and big>=2 and best>=20*f: wild.append("meets the proof, 15-25k followers")
        if posts and posts<=150 and f/posts>=100 and big>=1: wild.append("new and fast-growing")
        if big>=2 and best>=10*f and best<20*f and f<=15000: wild.append("two big reels, ratio 10-20x")
    nearB=[]
    if not B:
        miss=[n for n,ok in (("typical under 10k",typ>=10000),("typical under half of followers",typ>=0.5*f),("posts under 2 a week",wk>=2),("no reel in 45 days",fresh)) if not ok]
        if len(miss)==1 and typ>=5000: nearB=miss
    rows.append(dict(handle=u,A=A,B=B,wild="; ".join(wild),nearB="; ".join(nearB),followers=f,posts=posts,typical_reel=typ,typical_vs_followers=round(typ/f,2),reels_over_40k=f"{big}/{len(v)}",best=best,best_vs_followers=round(best/f),posts_per_week=wk,
        latest=str(T(rr[-1]).date()),trade=bool(TRADE.search(bio+" "+u+" "+(x.get("fullName") or ""))),business=bool(x.get("isBusinessAccount")),followed_by=",".join(g.get(u.lower(),[])),australia=au,bio=bio.replace("\n"," ")[:110]))
print("Australian accounts with reel data:",len(rows))
a=[r for r in rows if r["A"]]; w=[r for r in rows if r["wild"]]; b=[r for r in rows if r["B"]]; nb=[r for r in rows if r["nearB"]]
print("SET A core:",len(a),"(trade",sum(r["trade"] for r in a),") | wildcards:",len(w),"(trade",sum(r["trade"] for r in w),")",dict(collections.Counter(x for r in w for x in r["wild"].split("; "))))
print("SET B:",len(b),"(trade",sum(r["trade"] for r in b),") | near B:",len(nb),dict(collections.Counter(r["nearB"] for r in nb)))
print("in both A core and B:",sum(1 for r in rows if r["A"] and r["B"]))
D="/home/user/creator-sourcing/data/"
ca=["handle","tier","why","followers","typical_reel","reels_over_40k","best","best_vs_followers","posts_per_week","latest","trade","business","followed_by","australia","bio"]
out=[dict(r,tier="Core",why="2+ reels over 40k, best 20x+") for r in sorted(a,key=lambda r:(not r["trade"],-r["best_vs_followers"]))]+[dict(r,tier="Wildcard",why=r["wild"]) for r in sorted(w,key=lambda r:(not r["trade"],-r["best_vs_followers"]))]
wr=csv.DictWriter(open(D+"set-a.csv","w",newline=""),ca,extrasaction="ignore"); wr.writeheader(); wr.writerows(out)
cb=["handle","tier","why","followers","typical_reel","typical_vs_followers","reels_over_40k","posts_per_week","latest","trade","business","followed_by","australia","bio"]
outb=[dict(r,tier="Core",why="meets all four tests") for r in sorted(b,key=lambda r:(not r["trade"],-r["typical_reel"]))]+[dict(r,tier="Near",why=r["nearB"]) for r in sorted(nb,key=lambda r:(not r["trade"],-r["typical_reel"]))]
wr=csv.DictWriter(open(D+"set-b.csv","w",newline=""),cb,extrasaction="ignore"); wr.writeheader(); wr.writerows(outb)
print("\nA WILDCARDS, trade first:")
for r in [x for x in out if x["tier"]=="Wildcard"][:26]: print(f"  {r['handle']:<27} f={r['followers']:>6} typ={r['typical_reel']:>6} 40k={r['reels_over_40k']:<5} best x{r['best_vs_followers']:<5} {r['posts_per_week']:>4}/wk {'T' if r['trade'] else ' '} | {r['why'][:44]:<44} | {r['bio'][:38]}")
print("\nSET B core + near (trade first):")
for r in outb[:30]: print(f"  {r['tier']:<5} {r['handle']:<27} f={r['followers']:>6} typ={r['typical_reel']:>7} x{r['typical_vs_followers']:<5} {r['posts_per_week']:>4}/wk {'T' if r['trade'] else ' '} | {r['why'][:30]:<30} | {r['bio'][:38]}")
