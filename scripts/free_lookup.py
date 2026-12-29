# Run from the repo root: python3 scripts/free_lookup.py SECONDS
import os, json, time, urllib.request, urllib.parse, sys, datetime as dt
tok=os.environ["DL_AU_ACCESS_TOKEN"]; BUDGET=int(sys.argv[1]); CEIL=55; OUT="lookup/graph_lookup.json"; t0=time.time()
def g(path,**p):
    p["access_token"]=tok
    try:
        with urllib.request.urlopen("https://graph.facebook.com/v21.0/"+path+"?"+urllib.parse.urlencode(p),timeout=40) as r: return json.load(r), dict(r.headers)
    except urllib.error.HTTPError as e:
        try: return {"error":json.load(e)["error"].get("message","")[:100]}, dict(e.headers)
        except Exception: return {"error":str(e.code)}, {}
    except Exception as e: return {"error":"network: "+type(e).__name__}, {}
acc,_=g("me/accounts",fields="instagram_business_account{id}",limit="50")
ig=[a["instagram_business_account"]["id"] for a in acc["data"] if a.get("instagram_business_account")][0]
todo=json.load(open("lookup/lookup_todo.json"))["order"]; done=json.load(open(OUT)) if os.path.exists(OUT) else {}
team={"lukefromlid","joelfromlid","justmegbarclay","taylajaynepfitzner","mattjbed","diggerlid"}
F="username,name,biography,website,followers_count,follows_count,media_count,media.limit(12){like_count,comments_count,timestamp,media_type,media_product_type,view_count,permalink}"
left=[u for u in todo if u not in done and u not in team]; n=0; net=0
print("start: stored",len(done),"left",len(left),flush=True)
for u in left:
    if time.time()-t0>BUDGET: break
    h=dt.datetime.now(dt.timezone.utc); 
    while (h.hour==20 and h.minute>=30) or h.hour==21 or (h.hour==22 and h.minute<30):   # leave the morning listener's window alone (Melbourne 7:30-9:30am)
        if time.time()-t0>BUDGET: break
        time.sleep(300); h=dt.datetime.now(dt.timezone.utc)
    r,hd=g(ig,fields=f"business_discovery.username({u}){{{F}}}"); n+=1
    if r.get("error","").startswith("network"):
        net+=1
        if net>=5: print("stopping: repeated network errors"); break
        time.sleep(30); continue
    use=json.loads(hd.get("x-app-usage") or hd.get("X-App-Usage") or "{}"); peak=max(use.values() or [0])
    if "error" in r and ("limit" in r["error"].lower() or "#4" in r["error"] or "#17" in r["error"] or "#32" in r["error"]):
        print("rate limited, waiting 15 min:",r["error"][:60],flush=True); time.sleep(900); continue
    done[u]=r.get("business_discovery") or {"unreadable":r.get("error","")}
    if n%25==0: json.dump(done,open(OUT,"w"))
    if n%100==0: print(dt.datetime.now().strftime("%H:%M"),"this run",n,"stored",len(done),"usage",peak,flush=True)
    if peak>=CEIL:
        json.dump(done,open(OUT,"w")); time.sleep(600)
    else: time.sleep(1.5)
json.dump(done,open(OUT,"w"))
ok=sum(1 for v in done.values() if "unreadable" not in v)
print("end: this run",n,"| stored",len(done),"| readable",ok,"| left",len([u for u in todo if u not in done and u not in team]))
