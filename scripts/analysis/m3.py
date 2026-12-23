import json, collections, statistics as st, csv, re
C={r["u"]:r for r in json.load(open("mech/class.json"))}
R=collections.defaultdict(dict); caps=collections.defaultdict(str)
for x in json.load(open("mech/reels.json")):
    u=x.get("ownerUsername")
    if x.get("error") or not x.get("videoPlayCount") or u not in C: continue
    R[u][x["shortCode"]]=(x["timestamp"][:10],x["videoPlayCount"]); caps[u]+=" "+(x.get("caption") or "")[:200]
HANDS=re.compile(r"rebuild|repair|replac|undercarriage|engine|gearbox|transmission|hydraulic|injector|turbo|bearing|service|diagnos|breakdown|fitter|spanner|workshop|field|site",re.I)
rows=[]
for u,r in R.items():
    c=C[u]; v=[x for _,x in r.values()]; f=c["f"]
    if len(v)<4: continue
    typ=int(st.median(v)); big=sum(x>=40000 for x in v); k10=sum(x>=10000 for x in v)
    steady=typ>=f and big>=2
    label="Steady" if steady else "Near steady" if (typ>=f and k10>=2) or big>=2 else "Spiky only" if any(x>=40000 and x>=20*f for x in v) else "Small"
    rows.append(dict(handle=u,label=label,followers=f,typical_reel=typ,typical_vs_followers=round(typ/f,2),reels_over_40k=big,reels_over_10k=k10,reels_seen=len(v),best=max(v),
        latest=max(d for d,_ in r.values()),kind=c["kind"],diesel_heavy=c["diesel"],mobile_cue=c["mobile"],gender_cue=c["cue"],australia=c["au"],hands_on=len(HANDS.findall(caps[u])),source=c["src"],bio=c["bio"]))
o={"Steady":0,"Near steady":1,"Spiky only":2,"Small":3}
rows.sort(key=lambda r:(o[r["label"]],-r["typical_reel"]))
print("accounts with 4+ reels:",len(rows),dict(collections.Counter(r["label"] for r in rows)))
print("typical reel, median across accounts:",st.median(r["typical_reel"] for r in rows),"| accounts with typical reel >= 5k:",sum(r["typical_reel"]>=5000 for r in rows))
for r in rows[:40]: print(f"{r['handle']:<30} {r['label']:<11} f={r['followers']:>6} typ={r['typical_reel']:>6} x{r['typical_vs_followers']:<5} 40k={r['reels_over_40k']} 10k={r['reels_over_10k']}/{r['reels_seen']:<2} best={r['best']:>8} {r['kind']:<8} dsl={int(r['diesel_heavy'])} mob={int(r['mobile_cue'])} {r['gender_cue']:<6} {r['australia']:<9}| {r['bio'][:55]}")
w=csv.DictWriter(open("/home/user/arb-discovery/mechanics-australia.csv","w",newline=""),list(rows[0])); w.writeheader(); w.writerows(rows)
