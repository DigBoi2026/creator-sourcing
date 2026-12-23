import json, collections, statistics as st, glob, os
from math import comb
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P.setdefault(x["username"],x)
R=collections.defaultdict(dict); OUT=collections.defaultdict(set); COM=collections.defaultdict(set)
files=[f for f in glob.glob("val/*reels*.json")+glob.glob("mech/*reels*.json")+["s3_reels.json","c_reels.json"]]
ncom=0
for f in files:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if x.get("error") or u not in P: continue
        if x.get("videoPlayCount"): R[u][x["shortCode"]]=(x["timestamp"],x["videoPlayCount"])
        for t in x.get("taggedUsers") or []: OUT[u].add(("tag",(t.get("username") or "").lower()))
        for m in x.get("mentions") or []: OUT[u].add(("tag",m.lower()))
        for c in x.get("coauthorProducers") or []: OUT[u].add(("tag",(c.get("username") or "").lower()))
        for c in x.get("latestComments") or []:
            o=(c.get("ownerUsername") or "").lower()
            if o and o!=u.lower(): COM[u].add(("com",o)); ncom+=1
acc={}
for u,r in R.items():
    f=P[u].get("followersCount") or 0; v=[a for _,a in sorted(r.values())[-12:]]
    if len(v)>=6 and f>0: acc[u]=(st.median(v)>=f and sum(a>=40000 for a in v)>=2)
base=sum(acc.values())/len(acc)
print(f"accounts labelled {len(acc)}, steady {sum(acc.values())} ({base:.0%}) | comment records seen {ncom}")
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c; pr=lambda k: comb(r1,k)*comb(n-r1,c1-k)/comb(n,c1); p0=pr(a)
    return sum(pr(k) for k in range(max(0,c1-(n-r1)),min(r1,c1)+1) if pr(k)<=p0*(1+1e-9))
for name,E in (("TAGS, MENTIONS, COLLABS",OUT),("COMMENTERS",COM)):
    node=collections.defaultdict(set)
    for u in acc:
        for k,n in E[u]:
            if n and n!=u.lower(): node[n].add(u)
    sup=[(n,a) for n,a in node.items() if len(a)>=3]
    print(f"\n== {name}: {len(node)} nodes, {len(sup)} linked to 3+ labelled accounts; accounts with any edge: {sum(1 for u in acc if E[u])}")
    rows=sorted(((sum(acc[u] for u in a),len(a),n) for n,a in sup),key=lambda t:(-t[0]/t[1],-t[1]))
    for s,k,n in rows[:14]: print(f"   {n:<28} steady {s}/{k} = {s/k:.0%}  (lift {s/k/base:.1f}x) {'IS LABELLED' if n in {a.lower() for a in acc} else ''}")
    # leave-one-out: does being linked to a steady-heavy node predict steady?
    hit=[0,0]; miss=[0,0]
    for u in acc:
        good=0
        for k,n in E[u]:
            others=node.get(n,set())-{u}
            if len(others)>=2 and sum(acc[o] for o in others)/len(others)>=2*base: good+=1
        t=hit if good else miss; t[0]+=acc[u]; t[1]+=1
    if hit[1] and miss[1]: print(f"   LEAVE-ONE-OUT: linked to a steady-heavy node -> steady {hit[0]}/{hit[1]} = {hit[0]/hit[1]:.0%} | not linked -> {miss[0]}/{miss[1]} = {miss[0]/miss[1]:.0%} | p = {fisher(hit[0],hit[1]-hit[0],miss[0],miss[1]-miss[0]):.4f}")
    json.dump({n:sorted(a) for n,a in node.items() if len(a)>=2},open(f"nodes_{name.split(',')[0].lower()}.json","w"))
# steady accounts linked to each other directly
S={u.lower() for u,s in acc.items() if s}; d=0
for u in acc:
    if acc[u]: d+=sum(1 for k,n in OUT[u]|COM[u] if n in S)
print("\ndirect links between two steady accounts:",d)
print("\n== DEGREE CHECK (commenters)")
node=collections.defaultdict(set)
for u in acc:
    for k,n in COM[u]: node[n].add(u)
deg={u:len(COM[u]) for u in acc}; q=sorted(deg.values()); cuts=[q[len(q)//3],q[2*len(q)//3]]
for lo,hi,nm in ((0,cuts[0],"few commenters"),(cuts[0],cuts[1],"middle"),(cuts[1],10**9,"many commenters")):
    hit=[0,0]; miss=[0,0]
    for u in acc:
        if not (lo<=deg[u]<hi): continue
        good=any(len(node[n]-{u})>=2 and sum(acc[o] for o in node[n]-{u})/len(node[n]-{u})>=2*base for k,n in COM[u])
        t=hit if good else miss; t[0]+=acc[u]; t[1]+=1
    print(f"   {nm:<16} ({lo}-{hi if hi<10**9 else 'up'} commenters): linked {hit[0]}/{hit[1]} | not linked {miss[0]}/{miss[1]}")
multi=[(n,a) for n,a in node.items() if len(a)>=2]
print("commenters seen on 2+ labelled accounts:",len(multi),"| on 3+:",sum(1 for n,a in multi if len(a)>=3),"| median distinct commenters per account:",st.median(deg.values()))
unl=collections.Counter()
good_nodes={n for n,a in node.items() if len(a)>=3 and sum(acc[o] for o in a)/len(a)>=2*base}
print("steady-heavy commenter nodes:",len(good_nodes),"| of these, themselves in our profile data:",sum(1 for n in good_nodes if n in {p.lower() for p in P}))
