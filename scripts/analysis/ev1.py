import json, collections, statistics as st, datetime as dt, re, sys, csv
sys.path.insert(0,"/home/user/arb-discovery"); from discover import au_grade
P={x["username"]:x for x in json.load(open("ev/profiles.json")) if x.get("username")}
for f in ["db/profile.json","mech/profiles.json","mech/search.json"]:
    for x in json.load(open(f)):
        if x.get("username") in("diggerblondie","ellittlefitter"): P.setdefault(x["username"],x)
R=collections.defaultdict(dict); other=collections.Counter()
for f in ["ev/reels.json","db/reels.json","mech/reels.json","val/c24_reels.json","s3_reels.json"]:
    for x in json.load(open(f)):
        u=x.get("ownerUsername")
        if x.get("error") or not x.get("videoPlayCount"): continue
        if u in P: R[u].setdefault(x["shortCode"],x)
        elif f=="ev/reels.json": other[(x.get("inputUrl") or "").rstrip("/").split("/")[-1]]+=1
T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
MACH=re.compile(r"komatsu|caterpillar|\bcat\b|hitachi|jcb|kobelco|volvo|liebherr|excavator|digger|dozer|grader|loader|undercarriage|\btracks?\b|roller|sprocket|fitter|hydraulic|engine|gearbox|rebuild|strip|refit|servic|repair|diesel|mechanic|machin|tractor|truck|blast|drill|formwork|concrete|chainsaw|mower|mowing|stump|4x4|4wd|\bram\b|tow|caravan|ute\b|rig\b",re.I)
order=["diggerblondie","ellittlefitter","roamin_in_a_ram","lawto_diggin","demolition.dave.blasting","jadaminiformwork","mowlikeagirl","treerangearborists","keenasmuscat","diggerbry","lukee.williamson"]
out=[]
for u in order:
    x=P.get(u); rr=sorted(R.get(u,{}).values(),key=T)
    if not x: print(u,"NO PROFILE"); continue
    f=x.get("followersCount") or 0; posts=x.get("postsCount") or 0
    lp=[q for q in x.get("latestPosts",[]) if q.get("ownerUsername")==u]
    g=au_grade(x.get("biography"),x.get("externalUrl"),[q.get("locationName") for q in lp]+[a.get("locationName") for a in rr])[0]
    bio=(x.get("biography") or "").replace("\n"," ")
    if len(rr)<4: out.append(dict(handle=u,followers=f,posts=posts,reels=len(rr),australia=g,bio=bio[:90],note=f"too few own reels ({len(rr)}); {other[u]} reels on the profile belong to other accounts")); continue
    unp=[a for a in rr if not a.get("isPinned")] or rr; v=[a["videoPlayCount"] for a in unp]; l12=v[-12:]
    days=max((T(rr[-1])-T(rr[0])).days,1); cad=len(rr)/days*7
    ht=collections.Counter(h.lower() for a in rr for h in (a.get("hashtags") or [])); top=(ht.most_common(1)[0][1]/len(rr)) if ht else 0
    text=lambda a:(a.get("caption") or "")+" "+" ".join(a.get("hashtags") or [])
    mach=sum(1 for a in rr if MACH.search(text(a)))/len(rr)
    typ=int(st.median(l12)); big=sum(a>=40000 for a in l12)
    steady=typ>=f and big>=2
    out.append(dict(handle=u,followers=f,posts=posts,reels=len(rr),span_days=days,reels_per_week=round(cad,1),typical_reel=typ,typical_vs_followers=round(typ/f,2),over_40k=f"{big}/{len(l12)}",best=max(v),latest=str(T(rr[-1]).date()),
        steady="Steady" if steady else "Near" if big>=2 or (typ>=0.5*f and big>=1) else "No",work_share=round(mach,2),top_hashtag_share=round(top,2),median_secs=int(st.median([a.get("videoDuration") or 0 for a in rr])),
        original_audio=round(sum(1 for a in rr if (a.get("musicInfo") or {}).get("uses_original_audio"))/len(rr),2),paid=sum(1 for a in rr if a.get("paidPartnership")),
        tags_diggerlid=sum(1 for a in rr if "diggerlid" in text(a).lower() or "diggerlid" in " ".join(a.get("mentions") or []).lower()),
        core=sum([mach>=0.5,typ>=0.8*f,cad>=2.5,top>=0.5]),australia=g,top_tags=",".join(h for h,_ in ht.most_common(5)),bio=bio[:90],collab_reels_by_others=other[u]))
for o in out:
    if "note" in o: print(f"\n{o['handle']}: f={o['followers']} posts={o['posts']} AU={o['australia']} | {o['note']} | {o['bio']}"); continue
    print(f"\n{o['handle']}  f={o['followers']:,} posts={o['posts']} AU={o['australia']} | {o['bio']}")
    print(f"   reels {o['reels']} over {o['span_days']}d = {o['reels_per_week']}/wk | typical {o['typical_reel']:,} (x{o['typical_vs_followers']}) | over 40k {o['over_40k']} | best {o['best']:,} | latest {o['latest']} | STEADY: {o['steady']}")
    print(f"   work-topic share {o['work_share']} | top hashtag share {o['top_hashtag_share']} [{o['top_tags']}] | {o['median_secs']}s | original audio {o['original_audio']} | paid {o['paid']} | mentions diggerlid {o['tags_diggerlid']} | shared traits {o['core']}/4 (+person) | others' reels on profile {o['collab_reels_by_others']}")
keys=sorted({k for o in out for k in o}); w=csv.DictWriter(open("/home/user/arb-discovery/partner-eval.csv","w",newline=""),keys); w.writeheader(); w.writerows(out)
