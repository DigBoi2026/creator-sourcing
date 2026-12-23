import json, collections, datetime as dt, statistics as st, csv
from math import comb
D=lambda s: dt.date.fromisoformat(s[:10])
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c; pr=lambda k: comb(r1,k)*comb(n-r1,c1-k)/comb(n,c1); p0=pr(a)
    return sum(pr(k) for k in range(max(0,c1-(n-r1)),min(r1,c1)+1) if pr(k)<=p0*(1+1e-9))
P={}
for f in ["val/profiles.json","val/profiles2.json","val/t_profiles.json","s2_profiles.json","c_profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username"): P[x["username"]]=x
pick=set(json.load(open("val/c24_groups.json")))
oos=set(json.load(open("val/t_groups.json")))|{x["u"] for x in json.load(open("s3_result.json"))}|set(json.load(open("c_in.json"))["username"])
R=collections.defaultdict(dict); other=0
for x in json.load(open("val/c24_reels.json")):
    if x.get("error") or not x.get("videoPlayCount"): continue
    u=x.get("ownerUsername")
    if u in pick: R[u][x["shortCode"]]=(D(x["timestamp"]),x["videoPlayCount"])
    else: other+=1
rows=[]
for u,r in R.items():
    r=sorted(r.values()); f=P[u].get("followersCount") or 0
    if len(r)<20 or not f: continue
    lab=[v for _,v in r[:-12]]; out=[v for _,v in r[-12:]]
    rows.append(dict(u=u,f=f,oos=u in oos,nlab=len(lab),lab_med=int(st.median(lab)),lab_40k=sum(v>=40000 for v in lab),
        steady=st.median(lab)>=f and sum(v>=40000 for v in lab)>=2, spiky=any(v>=40000 and v>=20*f for v in lab),
        out_med=int(st.median(out)),out_40k=sum(v>=40000 for v in out),span=(r[-12][0]-r[0][0]).days))
print(f"accounts scraped {len(R)}, with 20+ own reels {len(rows)}, reels owned by other accounts {other}")
def rep(rows,name):
    print("==",name,len(rows),"accounts")
    for key in ("steady","spiky"):
        a=[r for r in rows if r[key]]; b=[r for r in rows if not r[key]]
        if not a or not b: print("  ",key,"pass",len(a)); continue
        h1=sum(r["out_40k"]>=1 for r in a); h0=sum(r["out_40k"]>=1 for r in b); k1=sum(r["out_40k"]>=2 for r in a); k0=sum(r["out_40k"]>=2 for r in b)
        print(f"  {key:<6} pass n={len(a):>2}: any later reel over 40k {h1}/{len(a)} = {h1/len(a):.0%}; 2+ later {k1}/{len(a)} = {k1/len(a):.0%}; later typical reel {st.median(r['out_med'] for r in a):,.0f}; later typical >= followers {sum(r['out_med']>=r['f'] for r in a)}/{len(a)}")
        print(f"  {key:<6} fail n={len(b):>2}: any {h0}/{len(b)} = {h0/len(b):.0%}; 2+ later {k0}/{len(b)} = {k0/len(b):.0%}; later typical reel {st.median(r['out_med'] for r in b):,.0f}; later typical >= followers {sum(r['out_med']>=r['f'] for r in b)}/{len(b)} | p(any)={fisher(h1,len(a)-h1,h0,len(b)-h0):.4f} p(2+)={fisher(k1,len(a)-k1,k0,len(b)-k0):.4f}")
rep(rows,"ALL"); rep([r for r in rows if r["oos"]],"ACCOUNTS NEVER USED TO FORM THE RULE")
only_spiky=[r for r in rows if r["spiky"] and not r["steady"]]; 
print("spiky but not steady:",len(only_spiky),"-> any later 40k",sum(r["out_40k"]>=1 for r in only_spiky),"| 2+ later",sum(r["out_40k"]>=2 for r in only_spiky),"| later typical",st.median(r["out_med"] for r in only_spiky) if only_spiky else None)
print("median days covered by the label window:",st.median(r["span"] for r in rows))
for r in sorted(rows,key=lambda r:(-r["steady"],-r["out_med"])):
    if r["steady"]: print(f"   {r['u']:<28} f={r['f']:>6} earlier: typical {r['lab_med']:>7}, {r['lab_40k']}/{r['nlab']} over 40k -> later 12: typical {r['out_med']:>7}, {r['out_40k']}/12 over 40k | {(P[r['u']].get('biography') or '')[:45]!r}")
w=csv.DictWriter(open("/home/user/arb-discovery/confirmation-24-reels.csv","w",newline=""),["u","f","steady","spiky","nlab","lab_med","lab_40k","out_med","out_40k","oos","span"]); w.writeheader(); w.writerows(rows)
