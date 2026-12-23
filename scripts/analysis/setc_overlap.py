import json, collections, math, glob
F=json.load(open("setc/following.json"))
tot={'ellittlefitter':27,'diggerblondie':147,'roamin_in_a_ram':2583,'tradie.dad':8804,'earthworkshub':5819,'embe_hire_healsjack_':1043,'blonde_mechanics':172,'hopkinsconstruction':7177,'thedirtcartel':622,'lawto_diggin':313}
seeds=set(tot); by=collections.defaultdict(set); meta={}
for x in F:
    u=(x.get("username") or "").lower(); s=x.get("username_scrape")
    if not u or u in seeds: continue
    by[u].add(s); meta[u]=(x.get("full_name") or "", str(x.get("is_verified"))=="True", str(x.get("is_private"))=="True")
w={s:1/math.log10(max(tot[s],10)) for s in tot}
print("distinct accounts followed:",len(by),"| by 2+ partners:",sum(len(v)>=2 for v in by.values()),"| by 3+:",sum(len(v)>=3 for v in by.values()),"| by 4+:",sum(len(v)>=4 for v in by.values()))
print("partners following each other:",{s:sorted({x.get('username') for x in F if x.get('username_scrape')==s and x.get('username') in seeds}) for s in tot})
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json","ev/profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username"): P[x["username"].lower()]=x.get("followersCount")
rows=sorted(((sum(w[s] for s in v),len(v),u) for u,v in by.items()),reverse=True)
print("already in our data among 2+:",sum(1 for sc,n,u in rows if n>=2 and u in P))
for sc,n,u in rows[:45]: print(f"  {u:<30} by {n} ({','.join(sorted(a[:8] for a in by[u]))}) {'VERIFIED' if meta[u][1] else '':<8} {'private' if meta[u][2] else '':<7} known_f={P.get(u,'')} | {meta[u][0][:35]}")
# selection for profile lookup: followed by 2+, or by any selective partner (follows < 350), not private
sel=[u for sc,n,u in rows if not meta[u][2] and (n>=2 or any(tot[s]<350 for s in by[u]))]
print("to look up:",len(sel),"| of which followed by 2+:",sum(len(by[u])>=2 for u in sel))
json.dump({"by":{u:sorted(v) for u,v in by.items()},"sel":sel,"meta":meta},open("setc/graph.json","w"))
