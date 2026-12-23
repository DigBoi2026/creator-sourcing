import json, re, sys, glob, collections
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade
g=json.load(open("setc/graph.json")); by=g["by"]; team={"diggerlid","joelfromlid","lukefromlid","justmegbarclay","taylajaynepfitzner","mattjbed"}
P={}
for f in glob.glob("val/*profiles*.json")+glob.glob("mech/*profiles*.json")+["mech/search.json","s2_profiles.json","c_profiles.json","ev/profiles.json","setc/profiles.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P[x["username"].lower()]=x
tot={'ellittlefitter':27,'diggerblondie':147,'roamin_in_a_ram':2583,'tradie.dad':8804,'earthworkshub':5819,'embe_hire_healsjack_':1043,'blonde_mechanics':172,'hopkinsconstruction':7177,'thedirtcartel':622,'lawto_diggin':313}
BRAND=re.compile(r"official|®|™|\bshop\b|store|suppl|manufactur|\bbrand\b|workwear|apparel|clothing|eyewear|\btools?\b|products?\b|dealer|distributor|attachments|machinery sales|equipment sales|\bapp\b|software|accessor|order (now|online)|free shipping|code\b.*off|est\.? ?\d{4}|since \d{4}|magazine|podcast|media\b|platform|news\b|page\b|community|training|recruit|charity|foundation|association|\bteam\b",re.I)
OPBIZ=re.compile(r"\bpty\b|\bltd\b|earthmov|excavation|civil|plant hire|\bhire\b|contract|servic|landscap|construct|plumb|electrical|concret|demolition|haulage|quarry|📞|\b04\d\d ?\d{3} ?\d{3}\b|quote",re.I)
TRADE=re.compile(r"operator|fitter|mechanic|apprentice|tradie|chippy|carpent|sparky|electrician|plumber|excavat|digger|dozer|grader|earthmov|civil|diesel|mining|fifo|farmer|truck|welder|boilermaker|builder|landscap|concret",re.I)
rows=[]
for u in g["sel"]:
    if u in team or u not in P: continue
    x=P[u]; f=x.get("followersCount") or 0; bio=(x.get("biography") or ""); text=f"{bio} {x.get('fullName') or ''} {x.get('businessCategoryName') or ''}"
    lp=[q for q in x.get("latestPosts",[]) if (q.get("ownerUsername") or "").lower()==u]
    au=au_grade(bio,x.get("externalUrl"),[q.get("locationName") for q in lp])[0]
    vids=sum(1 for q in lp if q.get("type")=="Video")
    kind="brand or media" if (BRAND.search(text) or f>150000) else "trade business" if OPBIZ.search(text) and (x.get("isBusinessAccount") or re.search(r"\bpty\b|\bltd\b|📞|quote|\bhire\b",text,re.I)) else "person" 
    rows.append(dict(handle=u,followed_by=len(by[u]),partners=",".join(sorted(by[u])),selective=sum(1 for s in by[u] if tot[s]<700),kind=kind,trade=bool(TRADE.search(text+" "+u)),followers=f,follows=x.get("followsCount") or 0,posts=x.get("postsCount") or 0,videos_in_last_12=vids,private=bool(x.get("private")),verified=bool(x.get("verified")),australia=au,name=x.get("fullName") or "",bio=bio.replace("\n"," ")[:110]))
print("profiled:",len(rows)); c=collections.Counter((r["kind"],r["australia"] in("confirmed","likely")) for r in rows); print({f"{k} / AU={a}":v for (k,a),v in sorted(c.items())})
aus=[r for r in rows if r["australia"] in("confirmed","likely","check") and not r["private"]]
people=[r for r in aus if r["kind"]=="person" and 500<=r["followers"]<=80000]
print("Australian people 500-80k followers:",len(people),"| trade-related:",sum(r["trade"] for r in people),"| with 3+ videos:",sum(r["videos_in_last_12"]>=3 for r in people))
people.sort(key=lambda r:(-r["followed_by"],-r["selective"],-r["followers"]))
for r in people[:40]: print(f"  {r['handle']:<28} by {r['followed_by']} ({r['partners'][:44]:<44}) f={r['followers']:>6} v={r['videos_in_last_12']:>2} {'T' if r['trade'] else ' '} {r['australia']:<9}| {r['bio'][:52]}")
json.dump(rows,open("setc/class.json","w"))
scr=[r["handle"] for r in people if r["videos_in_last_12"]>=3 and (r["trade"] or r["followed_by"]>=2)]
biz=[r for r in aus if r["kind"]=="trade business" and r["videos_in_last_12"]>=4 and 500<=r["followers"]<=80000 and r["followed_by"]>=3]
print("creator-type to reel-scrape:",len(scr),"| trade businesses followed by 3+:",len(biz))
json.dump(scr[:48],open("setc/scrape.json","w"))
