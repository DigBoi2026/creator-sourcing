import json, collections, datetime as dt, math, random, statistics as st, os
from math import comb
POOL=os.environ.get("POOL")=="1"
D=lambda s: dt.date.fromisoformat(s[:10])
P={x["username"]:x for f in ["val/profiles.json","val/profiles2.json"]+(["s2_profiles.json","c_profiles.json"] if POOL else []) for x in json.load(open(f)) if x.get("username")}
own={"spike":{**json.load(open("val/owners.json"))["spike"],**json.load(open("val/owners2.json"))}}
G={"S":json.load(open("val/groups.json"))["S"]+json.load(open("val/groups2.json")),"C":json.load(open("val/groups.json"))["C"]}
reel_files=["val/reels.json","val/reels2.json"]
if POOL:
    res=[x["u"] for x in json.load(open("s3_result.json"))]; G["S"]+=res; G["C"]+=json.load(open("c_in.json"))["username"]; reel_files+=["s3_reels.json","c_reels.json"]
    for x in json.load(open("s1_hashtag.json")):
        u=x.get("ownerUsername")
        if u in res and x.get("videoPlayCount") and x["timestamp"]>="2025-12-15": own["spike"].setdefault(u,[]).append((x["timestamp"][:10],x["videoPlayCount"]-(x.get("fbPlayCount") or 0),x["shortCode"]))
ALL=[x for f in reel_files for x in json.load(open(f))]
R=collections.defaultdict(dict); collab=0; tot=0
for x in ALL:
    if x.get("error") or not x.get("videoPlayCount"): continue
    tot+=1; u=x.get("ownerUsername")
    if u in P: R[u][x["shortCode"]]=(D(x["timestamp"]),x["videoPlayCount"])
    else: collab+=1
for u,r in own["spike"].items():
    if u in G["S"]:
        for t,v,sc in r: R[u].setdefault(sc,(D(t),v))
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c; pr=lambda k: comb(r1,k)*comb(n-r1,c1-k)/comb(n,c1); p0=pr(a)
    return sum(pr(k) for k in range(max(0,c1-(n-r1)),min(r1,c1)+1) if pr(k)<=p0*(1+1e-9))
def rr(a,n1,c,n2):
    if min(a,c)==0: return None
    r=(a/n1)/(c/n2); se=math.sqrt(1/a-1/n1+1/c-1/n2); return r, r*math.exp(-1.96*se), r*math.exp(1.96*se)
def spike_group(gap=15, minlater=3):
    out=[]
    for u in G["S"]:
        f=P[u]["followersCount"]; reels=list(R[u].values()); sp=sorted((d,v) for d,v in reels if v>=40000 and v>=20*f)
        if not sp: continue
        first=sp[0][0]; later=[(d,v) for d,v in reels if (d-first).days>=gap]
        if len(later)<minlater: continue
        n2=sum(1 for d,v in later if v>=40000 and v>=20*f)
        early=sum(1 for d,v in reels if 0<=(d-first).days<gap and v>=40000 and v>=20*f)
        out.append(dict(u=u,f=f,first=first,best=sp and max(v for _,v in sp),later=len(later),again=n2,early=early,med=st.median(v for _,v in later)))
    return out
def ctrl_group(minreels=3):
    out=[]
    for u in G["C"]:
        f=P[u]["followersCount"]; reels=list(R[u].values())
        if len(reels)<minreels: continue
        out.append(dict(u=u,f=f,reels=len(reels),spikes=sum(1 for d,v in reels if v>=40000 and v>=20*f),med=st.median(v for _,v in reels)))
    return out
S=spike_group(); C=ctrl_group()
a=sum(1 for s in S if s["again"]); c=sum(1 for x in C if x["spikes"])
print(f"reels scraped {tot}, collab reels owned by others {collab}")
print(f"PRIMARY  spike group: {a}/{len(S)} = {a/len(S):.1%} spiked again | controls: {c}/{len(C)} = {c/len(C):.1%} spiked")
print("  Fisher two-sided p =",f"{fisher(a,len(S)-a,c,len(C)-c):.4f}","| risk ratio, 95% CI:",rr(a,len(S),c,len(C)))
ra=sum(s["again"] for s in S); rn=sum(s["later"] for s in S); ca=sum(x["spikes"] for x in C); cn=sum(x["reels"] for x in C)
print(f"  per reel: spike group {ra}/{rn} = {ra/rn:.2%} | controls {ca}/{cn} = {ca/cn:.2%} | mean reels per account {rn/len(S):.1f} vs {cn/len(C):.1f}")
random.seed(1); bs=[]
for _ in range(4000):
    s=[random.choice(S) for _ in S]; k=[random.choice(C) for _ in C]
    x=sum(i["again"] for i in s)/sum(i["later"] for i in s); y=sum(i["spikes"] for i in k)/sum(i["reels"] for i in k)
    bs.append(x-y)
bs.sort(); print(f"  per-reel difference, account-level bootstrap 95% CI: {bs[100]:.2%} to {bs[3900]:.2%}")
print("followers median: spike",st.median(s["f"] for s in S),"controls",st.median(x["f"] for x in C),"| typical reel median: spike later reels",st.median(s["med"] for s in S),"controls",st.median(x["med"] for x in C))
for gap,ml in ((30,3),(15,6),(60,3)):
    s2=spike_group(gap,ml); a2=sum(1 for s in s2 if s["again"]); c2=ctrl_group(ml); cc=sum(1 for x in c2 if x["spikes"])
    print(f"SENS gap {gap}d, min {ml} reels: {a2}/{len(s2)} = {a2/len(s2):.1%} vs {cc}/{len(c2)} = {cc/len(c2):.1%} p={fisher(a2,len(s2)-a2,cc,len(c2)-cc):.4f}")
for lo,hi in ((0,2000),(2000,10000),(10000,50001)):
    s2=[s for s in S if lo<=s["f"]<hi]; c2=[x for x in C if lo<=x["f"]<hi]
    if s2 and c2: print(f"BAND {lo}-{hi}: spike {sum(1 for s in s2 if s['again'])}/{len(s2)} | controls {sum(1 for x in c2 if x['spikes'])}/{len(c2)}")
e1=[s for s in S if s["early"]>=2]; e0=[s for s in S if s["early"]<2]
print(f"DOSE  2+ spikes in first fortnight: {sum(1 for s in e1 if s['again'])}/{len(e1)} repeat later | single first spike: {sum(1 for s in e0 if s['again'])}/{len(e0)}")
# same-method split inside latest reels: older half labels, newer half outcome (all accounts, scraped reels only)
t=collections.Counter()
SC=ALL; RR=collections.defaultdict(list)
for x in SC:
    u=x.get("ownerUsername")
    if not x.get("error") and x.get("videoPlayCount") and u in P and u in set(G["S"])|set(G["C"]): RR[u].append((D(x["timestamp"]),x["videoPlayCount"]))
for u,reels in RR.items():
    if len(reels)<8: continue
    reels.sort(); f=P[u]["followersCount"]; h=len(reels)//2
    lab=any(v>=40000 and v>=20*f for _,v in reels[:h]); outc=any(v>=40000 and v>=20*f for _,v in reels[h:]); t[(lab,outc)]+=1
print(f"SPLIT (older half -> newer half, 8+ reels): spiked earlier {t[(True,True)]}/{t[(True,True)]+t[(True,False)]} spiked later | not spiked earlier {t[(False,True)]}/{t[(False,True)]+t[(False,False)]} | p={fisher(t[(True,True)],t[(True,False)],t[(False,True)],t[(False,False)]):.4f}")
json.dump({"S":[{**s,"first":str(s["first"])} for s in S],"C":C},open("val/result.json","w"))
print("TOP repeaters:"); 
for s in sorted([s for s in S if s["again"]],key=lambda s:-s["again"])[:25]: print(f"  {s['u']:<28} f={s['f']:>6} first {s['first']} best {s['best']:>9} later reels {s['later']:>2} later spikes {s['again']} | {(P[s['u']].get('biography') or '')[:60]!r}")
