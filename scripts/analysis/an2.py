import json, collections, datetime as dt, statistics as st, math
from math import comb
exec(open("an.py").read().split("def fisher")[0])
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c; pr=lambda k: comb(r1,k)*comb(n-r1,c1-k)/comb(n,c1); p0=pr(a)
    return sum(pr(k) for k in range(max(0,c1-(n-r1)),min(r1,c1)+1) if pr(k)<=p0*(1+1e-9))
members=set(G["S"])|set(G["C"])
A={}
for u in members:
    reels=sorted(R[u].values())
    if u in P and len(reels)>=8: A[u]=(P[u]["followersCount"],reels)
print("accounts with 8+ reels:",len(A))
def split(u): f,r=A[u]; h=len(r)//2; return f,r[:h],r[h:]
isp=lambda v,f: v>=40000 and v>=20*f
# 1 dose-response: spikes in older half -> any spike in newer half
t=collections.defaultdict(lambda:[0,0])
for u in A:
    f,o,n=split(u); k=sum(isp(v,f) for _,v in o); key="0" if k==0 else "1" if k==1 else "2+"
    t[key][0]+=any(isp(v,f) for _,v in n); t[key][1]+=1
print("DOSE older-half spikes -> newer-half any spike:",{k:f"{a}/{b} = {a/b:.0%}" for k,(a,b) in sorted(t.items())})
a,b=t["2+"]; c,d=t["0"]; print("  2+ vs 0: p =",round(fisher(a,b-a,c,d-c),4)); a1,b1=t["1"]; print("  1 vs 0: p =",round(fisher(a1,b1-a1,c,d-c),4))
# 2 same with absolute 40k outcome (no follower drift) and own-median outcome
for name,lab,out in (("40k absolute",lambda v,f,m:v>=40000,lambda v,f,m:v>=40000),("10x own older-half median",lambda v,f,m:v>=10*m,lambda v,f,m:v>=10*m)):
    t=collections.defaultdict(lambda:[0,0])
    for u in A:
        f,o,n=split(u); m=st.median(v for _,v in o); k=sum(lab(v,f,m) for _,v in o); key="0" if k==0 else "1" if k==1 else "2+"
        t[key][0]+=any(out(v,f,m) for _,v in n); t[key][1]+=1
    print(f"DOSE [{name}]:",{k:f"{a}/{b} = {a/b:.0%}" for k,(a,b) in sorted(t.items())})
# 3 does the typical reel predict? older-half median / followers tertiles -> newer half any spike
rows=[]
for u in A:
    f,o,n=split(u); rows.append((st.median(v for _,v in o)/f, any(isp(v,f) for _,v in n), st.median(v for _,v in o), st.median(v for _,v in n), f, sum(isp(v,f) for _,v in o)))
rows.sort(); k=len(rows)//3
for i,nm in enumerate(("low","mid","high")):
    seg=rows[i*k:(i+1)*k] if i<2 else rows[2*k:]
    print(f"TYPICAL/followers {nm}: ratio {seg[0][0]:.2f}-{seg[-1][0]:.2f} -> later spike {sum(r[1] for r in seg)}/{len(seg)} = {sum(r[1] for r in seg)/len(seg):.0%}")
# 4 regression to the mean: typical reel before vs after, by label
for key,sel in (("spiked in older half",lambda r:r[5]>=1),("no spike in older half",lambda r:r[5]==0)):
    seg=[r for r in rows if sel(r)]; print(f"TYPICAL REEL {key}: older-half median {st.median(r[2] for r in seg):.0f} -> newer-half median {st.median(r[3] for r in seg):.0f} (n={len(seg)})")
import statistics
x=[math.log(r[2]) for r in rows]; y=[math.log(r[3]) for r in rows]; mx,my=st.mean(x),st.mean(y)
print("correlation of typical reel views, older half vs newer half (log):",round(sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y)),2))
