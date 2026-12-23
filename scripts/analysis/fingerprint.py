import json, collections, statistics as st, datetime as dt, re
r=[x for x in json.load(open("db/reels.json")) if not x.get("error") and x.get("videoPlayCount")]
p=json.load(open("db/profile.json"))[0]
own=[x for x in r if x.get("ownerUsername")=="diggerblondie"]; f=p.get("followersCount")
T=lambda x: dt.datetime.fromisoformat(x["timestamp"].replace("Z","+00:00"))
own.sort(key=T); v=[x["videoPlayCount"] for x in own]; unp=[x for x in own if not x.get("isPinned")]
q=lambda a,k: sorted(a)[int(len(a)*k)] if a else None
print("PROFILE followers",f,"following",p.get("followsCount"),"posts",p.get("postsCount"),"business",p.get("isBusinessAccount"),"category",p.get("businessCategoryName"),"verified",p.get("verified"),"link",p.get("externalUrl"))
print("bio:",(p.get("biography") or "").replace("\n"," | "))
print(f"REELS own {len(own)} of {len(r)} returned; pinned {sum(1 for x in own if x.get('isPinned'))}; span {T(own[0]).date()} to {T(own[-1]).date()}")
days=(T(own[-1])-T(own[0])).days or 1; print(f"cadence: {len(own)/days*7:.1f} reels a week; gaps median {st.median([(T(b)-T(a)).days for a,b in zip(own,own[1:])])} days")
vv=[x["videoPlayCount"] for x in unp]
print(f"views (not pinned, n={len(vv)}): median {int(st.median(vv)):,} | p25 {q(vv,.25):,} | p75 {q(vv,.75):,} | max {max(vv):,} | typical/followers {st.median(vv)/f:.2f} | over 40k {sum(a>=40000 for a in vv)} | over followers {sum(a>=f for a in vv)} | over 20x followers {sum(a>=20*f for a in vv)}")
l12=[x["videoPlayCount"] for x in unp[-12:]]; print(f"latest 12: median {int(st.median(l12)):,}, over 40k {sum(a>=40000 for a in l12)}/12 -> steady rule: {st.median(l12)>=f and sum(a>=40000 for a in l12)>=2}")
print("pinned views:",[x["videoPlayCount"] for x in own if x.get("isPinned")])
d=[x.get("videoDuration") or 0 for x in own]; print(f"duration s: median {st.median(d):.0f}, p25 {q(d,.25):.0f}, p75 {q(d,.75):.0f}, max {max(d):.0f}; under 30s {sum(a<30 for a in d)}, 30-90s {sum(30<=a<90 for a in d)}, over 90s {sum(a>=90 for a in d)}")
lk=[x["likesCount"]/x["videoPlayCount"] for x in own if (x.get("likesCount") or 0)>0]; cm=[(x.get("commentsCount") or 0)/x["videoPlayCount"] for x in own]
print(f"likes/plays median {st.median(lk):.2%}; comments/plays median {st.median(cm):.2%}; comments per reel median {st.median([x.get('commentsCount') or 0 for x in own])}")
# duration vs views
long=[x["videoPlayCount"] for x in own if (x.get("videoDuration") or 0)>=60]; short=[x["videoPlayCount"] for x in own if (x.get("videoDuration") or 0)<60]
print(f"views by length: under 60s median {int(st.median(short)) if short else 0:,} (n={len(short)}) | 60s+ median {int(st.median(long)) if long else 0:,} (n={len(long)})")
ht=collections.Counter(h.lower() for x in own for h in (x.get("hashtags") or [])); print("hashtags per reel median",st.median([len(x.get("hashtags") or []) for x in own]),"| top:",ht.most_common(22))
mn=collections.Counter(m.lower() for x in own for m in (x.get("mentions") or [])); print("mentions:",mn.most_common(15))
print("paid partnership reels:",sum(1 for x in own if x.get("paidPartnership")),"| captions with #ad/code:",sum(1 for x in own if re.search(r"#ad\b|code |% off|discount",x.get("caption") or "",re.I)))
mu=collections.Counter(("original" if (x.get("musicInfo") or {}).get("uses_original_audio") else "licensed track") for x in own); print("audio:",dict(mu), "| sample:",[(x.get("musicInfo") or {}).get("song_name") for x in own[-6:]])
cl=[len(x.get("caption") or "") for x in own]; print("caption length chars median",st.median(cl),"| emoji in caption share",sum(1 for x in own if re.search("[\U0001F300-\U0001FAFF\U00002600-\U000027BF]",x.get("caption") or ""))/len(own))
hrs=collections.Counter(T(x).hour for x in own); wd=collections.Counter(T(x).strftime("%a") for x in own); print("post hour UTC:",sorted(hrs.items()),"| weekday:",dict(wd))
words=collections.Counter(w for x in own for w in re.findall(r"[a-z0-9]{3,}",re.sub(r"#\w+|@\w+","",(x.get("caption") or "").lower())))
stop=set("the and for with this that you your was are have from just not but all out new part off one get got can its our her his day what when how more some they them into over then too very been has had who why".split())
print("caption words:",[w for w,_ in words.most_common(70) if w not in stop][:45])
com=collections.Counter((c.get("ownerUsername") or "").lower() for x in own for c in (x.get("latestComments") or [])); com.pop("",None); com.pop("diggerblondie",None)
print("distinct commenters",len(com),"| repeat commenters:",[k for k,n in com.most_common(15) if n>=2])
book=json.load(open("/home/user/arb-discovery/state/commenters.json")); hit=[(c,len(book[c]["s"]),len(book[c]["s"])+len(book[c]["n"])) for c in com if c in book]
print("her commenters who also comment on our labelled Australian accounts:",len(hit),hit[:12])
print("top 8 reels:"); 
for x in sorted(own,key=lambda x:-x["videoPlayCount"])[:8]: print(f"   {x['videoPlayCount']:>9,} {T(x).date()} {x.get('videoDuration') or 0:>4.0f}s pinned={int(bool(x.get('isPinned')))} | {(x.get('caption') or '')[:95]!r}")
print("bottom 5:"); 
for x in sorted(own,key=lambda x:x["videoPlayCount"])[:5]: print(f"   {x['videoPlayCount']:>9,} {T(x).date()} {x.get('videoDuration') or 0:>4.0f}s | {(x.get('caption') or '')[:95]!r}")
json.dump({"hashtags":dict(ht),"commenters":list(com)},open("db/finger.json","w"))
