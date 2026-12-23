import json, re, sys, collections
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade
MECH=re.compile(r"diesel|mechanic|\bfitter\b|\bmech\b|field service|heavy (vehicle|plant|equipment|machinery)|plant fitter|undercarriage|auto ?elec|spanner|servic(e|ing)s? (truck|ute)|hydraulic|earthmoving (repairs|servic)",re.I)
DIESEL=re.compile(r"diesel|heavy (vehicle|plant|equipment|machinery|diesel)|plant fitter|\bHD\b|truck|earthmoving|mining|agricultur|farm machinery|excavator|undercarriage|\bfitter\b",re.I)
MOBILE=re.compile(r"mobile|field service|on[- ]?site|on[- ]?call|24/?7|breakdown|roadside|call ?out|fifo|touring|on the road|we come to you|remote|outback|swinging spanners all over",re.I)
MALE=re.compile(r"\bdad\b|\bfather\b|husband|\bhe/him\b|\bbloke\b|\bbearded?\b|\bmr\b|\bboy\b|\bson\b|brothers?\b|👨|🧔|👷‍♂️|👨‍🔧",re.I)
FEMALE=re.compile(r"\bmum\b|\bmom\b|\bmother\b|\bwife\b|\bshe/her\b|\bgirl\b|\bfemale\b|\bchick\b|\blady\b|\bqueen\b|blondie|👩|👷‍♀️|👩‍🔧|💅|🩷",re.I)
BIZ=re.compile(r"\bpty\b|\bltd\b|servic(e|ing)s?\b|repairs?\b|\bwe\b|\bour\b|book(ings?)? |quote|📞|\b04\d\d ?\d{3} ?\d{3}\b|workshop|specialis|\.com\.au",re.I)
own=json.load(open("mech/owners.json"))
P={}
for f in ["mech/profiles.json","mech/search.json"]:
    for x in json.load(open(f)):
        if x.get("username") and not x.get("error"): P.setdefault(x["username"],x)
rows=[]
for u,x in P.items():
    f=x.get("followersCount") or 0; bio=(x.get("biography") or ""); text=f"{bio} {x.get('fullName') or ''} {x.get('businessCategoryName') or ''} {u}"
    posts=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]
    caps=" ".join((q.get("caption") or "")[:200] for q in posts)
    g,_=au_grade(bio,x.get("externalUrl"),[q.get("locationName") for q in posts])
    mech=bool(MECH.search(text)); mechcap=len(MECH.findall(caps))
    rows.append(dict(u=u,f=f,au=g,mech=mech,mechcap=mechcap,diesel=bool(DIESEL.search(text+" "+caps)),mobile=bool(MOBILE.search(text)),
        vids=sum(1 for q in posts if q.get("type")=="Video"),private=bool(x.get("private")),
        kind="business" if (x.get("isBusinessAccount") and BIZ.search(text)) or len(BIZ.findall(text))>=2 else "person",
        cue="male" if MALE.search(text) and not FEMALE.search(text) else "female" if FEMALE.search(text) and not MALE.search(text) else "",
        src="search" if u not in own else "+".join(own[u]["tags"])[:40], bio=bio.replace("\n"," ")[:100]))
c=collections.Counter()
for r in rows:
    r["ok"]= r["au"] in("confirmed","likely","check") and 0<r["f"]<=60000 and (r["mech"] or r["mechcap"]>=2) and r["vids"]>=3 and not r["private"]
    c["all"]+=1; c["au"]+=r["au"] in("confirmed","likely","check"); c["mech"]+=r["mech"] or r["mechcap"]>=2; c["ok"]+=r["ok"]
print(dict(c)); ok=[r for r in rows if r["ok"]]
print("eligible:",len(ok),"| person",sum(r["kind"]=="person" for r in ok),"business",sum(r["kind"]=="business" for r in ok),"| mobile cue",sum(r["mobile"] for r in ok),"| diesel/heavy",sum(r["diesel"] for r in ok),"| cue male",sum(r["cue"]=="male" for r in ok),"female",sum(r["cue"]=="female" for r in ok))
print("AU mechanics with fewer than 3 videos (not scrapeable):",sum(1 for r in rows if r["au"] in("confirmed","likely","check") and (r["mech"] or r["mechcap"]>=2) and r["vids"]<3 and not r["private"]))
json.dump(rows,open("mech/class.json","w")); json.dump([r["u"] for r in ok],open("mech/scrape.json","w"))
for r in sorted(ok,key=lambda r:-r["f"])[:45]: print(f"  {r['u']:<30} f={r['f']:>6} {r['au']:<9} {r['kind']:<8} mob={int(r['mobile'])} dsl={int(r['diesel'])} v={r['vids']:>2} {r['cue']:<6} | {r['bio'][:70]}")
