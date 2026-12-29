# Run from the repo root: python3 scripts/analysis/label_free_lookup.py
import json, statistics as st, datetime as dt, re, sys, csv, collections
sys.path.insert(0,"scripts"); from discover import au_grade
D=json.load(open("lookup/graph_lookup.json")); via=json.load(open("lookup/lookup_todo.json"))["via"]
now=dt.datetime.now(dt.timezone.utc); T=lambda s: dt.datetime.strptime(s[:19],"%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
TRADE=re.compile(r"operator|fitter|mechanic|apprentice|tradie|chippy|carpent|sparky|electric|plumb|excavat|digger|dozer|grader|earthmov|earthwor|civil|diesel|mining|fifo|farm|truck|weld|boilermaker|builder|landscap|concret|formwork|fenc|roof|machin|hydraulic|engine|boring|quarry|arbor|tree|lawn|mow|construct",re.I)
rows=[]; c=collections.Counter()
for u,b in D.items():
    if "unreadable" in b: c["unreadable"]+=1; continue
    f=b.get("followers_count") or 0; bio=b.get("biography") or ""
    au=au_grade(bio,b.get("website"),[])[0]
    reels=[m for m in b.get("media",{}).get("data",[]) if m.get("media_product_type")=="REELS" and m.get("view_count") is not None]
    if not (0<f<=80000): c["over 80k or empty"]+=1; continue
    if au=="foreign": c["foreign"]+=1; continue
    if len(reels)<4: c["fewer than 4 reels in last 12 posts"]+=1; continue
    v=[m["view_count"] for m in reels]; typ=int(st.median(v)); big=sum(x>=40000 for x in v); best=max(v)
    wk=round(sum(1 for m in reels if (now-T(m["timestamp"])).days<=30)/30*7,1); fresh=min((now-T(m["timestamp"])).days for m in reels)<=45
    hits=sum(x>=40000 and x>=20*f for x in v); posts=b.get("media_count") or 0
    A=f<=15000 and big>=2 and best>=20*f; B=typ>=10000 and typ>=0.5*f and wk>=2 and fresh
    wild=[]
    if not A and f<=25000:
        if best>=100000 and best>=50*f: wild.append("one very big reel")
        if hits==1 and wk>=2: wild.append("one hit, posts often")
        if 15000<f<=25000 and big>=2 and best>=20*f: wild.append("meets the proof, 15-25k")
        if posts and posts<=150 and f/posts>=100 and big>=1: wild.append("new and fast-growing")
    lab="A core" if A and not B else "A core + B" if A and B else "B" if B else "A wildcard" if wild else "none"
    c[lab]+=1
    rows.append(dict(handle=u,label=lab,why="; ".join(wild),followers=f,posts=posts,typical_reel=typ,reels_over_40k=f"{big}/{len(v)}",best=best,posts_per_week=wk,trade=bool(TRADE.search(bio+" "+u+" "+(b.get("name") or ""))),followed_by=",".join(via.get(u,[])),australia=au,bio=bio.replace("\n"," ")[:110]))
print(dict(c))
o={"A core + B":0,"B":1,"A core":2,"A wildcard":3,"none":4}
rows.sort(key=lambda r:(o[r["label"]],-r["typical_reel"]))
for r in rows:
    if r["label"]!="none": print(f"  {r['label']:<11} {r['handle']:<28} f={r['followers']:>6} typ={r['typical_reel']:>7} 40k={r['reels_over_40k']:<5} best={r['best']:>8} {r['posts_per_week']:>4}/wk {'T' if r['trade'] else ' '} via {r['followed_by'][:22]:<22}| {r['why'][:22]:<22}| {r['bio'][:40]}")
print("strong typical but unlabelled:",[(r["handle"],r["followers"],r["typical_reel"]) for r in rows if r["label"]=="none" and r["typical_reel"]>=8000][:10])
w=csv.DictWriter(open("data/set-c-free-lookup.csv","w",newline=""),list(rows[0])); w.writeheader(); w.writerows(rows)
