import json, collections, statistics as st, glob, sys
sys.path.insert(0,"."); sys.path.insert(0,"/home/user/arb-discovery"); import apx
from discover import au_grade
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P.setdefault(x["username"],x)
R=collections.defaultdict(dict); COM=collections.defaultdict(set)
for f in glob.glob("val/*reels*.json")+glob.glob("mech/*reels*.json")+["s3_reels.json","c_reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if x.get("error") or u not in P: continue
        if x.get("videoPlayCount"): R[u][x["shortCode"]]=(x["timestamp"],x["videoPlayCount"])
        for c in x.get("latestComments") or []:
            o=(c.get("ownerUsername") or "").lower()
            if o and o!=u.lower(): COM[u].add(o)
acc={}
for u,r in R.items():
    f=P[u].get("followersCount") or 0; v=[a for _,a in sorted(r.values())[-12:]]
    if len(v)>=6 and f>0: acc[u]=(st.median(v)>=f and sum(a>=40000 for a in v)>=2)
base=sum(acc.values())/len(acc); node=collections.defaultdict(set)
for u in acc:
    for n in COM[u]: node[n].add(u)
known={p.lower() for p in P}
good={n:a for n,a in node.items() if len(a)>=3 and sum(acc[o] for o in a)/len(a)>=2*base and n not in known}
print("nodes to screen:",len(good))
json.dump({n:sorted(a) for n,a in good.items()},open("mech/node_targets.json","w"))
p=apx.run("apify~instagram-profile-scraper",{"usernames":sorted(good)},0.5,"mech/node_profiles.json")
keep=[]; info={}
for x in p:
    u=x.get("username")
    if not u or x.get("error"): continue
    f=x.get("followersCount") or 0; posts=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]
    g,_=au_grade(x.get("biography"),x.get("externalUrl"),[q.get("locationName") for q in posts]); v=sum(1 for q in posts if q.get("type")=="Video")
    a=good.get(u.lower(),set()); info[u]=(f,g,v,len(a),sum(acc[o] for o in a),(x.get("biography") or "").replace("\n"," ")[:70],bool(x.get("private")))
    if 0<f<=80000 and g in("confirmed","likely","check") and v>=3 and not x.get("private"): keep.append(u)
r=apx.run("apify~instagram-reel-scraper",{"username":keep,"resultsLimit":12,"skipPinnedPosts":True,"onlyPostsNewerThan":"2025-12-17"},0.8,"mech/node_reels.json",wait=540) if keep else []
V=collections.defaultdict(list)
for x in r:
    if not x.get("error") and x.get("videoPlayCount") and x.get("ownerUsername") in info: V[x["ownerUsername"]].append(x["videoPlayCount"])
out=[]
for u,(f,g,v,k,s,bio,priv) in info.items():
    vv=V.get(u,[])
    if len(vv)>=6:
        typ=int(st.median(vv)); big=sum(a>=40000 for a in vv)
        lab="Steady" if typ>=f and big>=2 else "Near steady" if big>=2 or (typ>=f*0.5 and big>=1) else "Not steady"
        out.append((["Steady","Near steady","Not steady"].index(lab),-typ,f"{lab:<11} {u:<26} f={f:>6} typ={typ:>6} 40k={big}/{len(vv):<2} best={max(vv):>8} AU={g:<9} comments on {s}/{k} steady | {bio}"))
    else:
        why="private" if priv else "over 80k" if f>80000 else "not Australian" if g not in("confirmed","likely","check") else "few videos" if v<3 else "few reels"
        out.append((3,0,f"{'Not screened':<11} {u:<26} f={f:>6} ({why}) AU={g:<9} comments on {s}/{k} steady | {bio}"))
for o in sorted(out): print(o[2])
scr=[o for o in out if o[0]<3]; print(f"\nscreened {len(scr)}: steady {sum(o[0]==0 for o in scr)}, near {sum(o[0]==1 for o in scr)}, not {sum(o[0]==2 for o in scr)} | base rate in labelled set {base:.0%}")
print("used now",round(apx.used(),2))
