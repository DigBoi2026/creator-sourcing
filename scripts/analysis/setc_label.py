import json, collections, statistics as st, datetime as dt, csv
rows=json.load(open("setc/class.json")); C={r["handle"]:r for r in rows}
R=collections.defaultdict(dict)
for f in ["setc/reels.json"]+["val/reels.json","val/reels2.json","val/c24_reels.json","mech/reels.json","mech/band_reels.json","c_reels.json","s3_reels.json","mech/lead_reels.json"]:
    for x in json.load(open(f)):
        u=(x.get("ownerUsername") or "").lower()
        if not x.get("error") and x.get("videoPlayCount") and u in C and not x.get("isPinned"): R[u].setdefault(x["shortCode"],x)
now=dt.datetime(2026,12,21,tzinfo=dt.timezone.utc); T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
for u,r in C.items():
    rr=sorted(R.get(u,{}).values(),key=T)[-12:]; f=r["followers"]
    r["set"]=""; r["typical_reel"]=""; r["reels_over_40k"]=""; r["posts_per_week"]=""
    if len(rr)<6 or f<=0: continue
    v=[a["videoPlayCount"] for a in rr]; typ=int(st.median(v)); big=sum(a>=40000 for a in v)
    wk=round(sum(1 for a in rr if (now-T(a)).days<=30)/30*7,1); fresh=(now-T(rr[-1])).days<=45
    hits=sum(a>=40000 and a>=20*f for a in v)
    a1=f<=15000 and big>=2 and max(v)>=20*f; b=typ>=10000 and typ>=0.5*f and wk>=2 and fresh
    r["set"]="+".join(n for n,ok in(("A1",a1),("B",b)) if ok) or ("A2" if f<=15000 and hits==1 and wk>=2 else "Watch" if hits==1 else "Neither")
    r["typical_reel"]=typ; r["reels_over_40k"]=f"{big}/{len(v)}"; r["posts_per_week"]=wk
lab=[r for r in rows if r["set"]]
print("labelled:",len(lab),dict(collections.Counter(r["set"] for r in lab)))
o={"A1+B":0,"B":1,"A1":2,"A2":3,"Watch":4,"Neither":5}
for r in sorted(lab,key=lambda r:(o[r["set"]],-r["typical_reel"])): print(f"  {r['set']:<7} {r['handle']:<27} f={r['followers']:>6} typ={r['typical_reel']:>7} 40k={r['reels_over_40k']:<5} {r['posts_per_week']:>4}/wk by {r['followed_by']} ({r['partners'][:40]}) | {r['bio'][:45]}")
# write intro sheet
aus=[r for r in rows if r["australia"] in("confirmed","likely","check") and not r["private"]]
def rank(r): return (o.get(r["set"],6), -r["followed_by"], -r["selective"], -r["followers"])
out=sorted(aus,key=rank)
cols=["handle","kind","set","followed_by","partners","followers","typical_reel","reels_over_40k","posts_per_week","trade","australia","verified","name","bio"]
w=csv.DictWriter(open("/home/user/arb-discovery/set-c-intros.csv","w",newline=""),cols,extrasaction="ignore"); w.writeheader(); w.writerows(out)
print("\nAustralian accounts in sheet:",len(out),dict(collections.Counter(r["kind"] for r in out)))
print("\nBRANDS / MEDIA followed by 3+ partners (Australian):")
for r in sorted([r for r in aus if r["kind"]=="brand or media" and r["followed_by"]>=3],key=lambda r:-r["followed_by"])[:16]: print(f"  {r['handle']:<28} by {r['followed_by']} f={r['followers']:>7} | {r['bio'][:60]}")
print("\nTRADE BUSINESSES followed by 3+ partners (Australian):")
for r in sorted([r for r in aus if r["kind"]=="trade business" and r["followed_by"]>=3],key=lambda r:-r["followed_by"])[:14]: print(f"  {r['handle']:<28} by {r['followed_by']} f={r['followers']:>7} | {r['bio'][:60]}")
