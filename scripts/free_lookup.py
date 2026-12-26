import os, json, time, urllib.request, urllib.parse, sys
tok=os.environ["DL_AU_ACCESS_TOKEN"]; N=int(sys.argv[1]); OUT="setc/graph_lookup.json"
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
todo=json.load(open("setc/lookup_todo.json"))["order"]; done=json.load(open(OUT)) if os.path.exists(OUT) else {}
team={"lukefromlid","joelfromlid","justmegbarclay","taylajaynepfitzner","mattjbed","diggerlid"}
F="username,name,biography,website,followers_count,follows_count,media_count,media.limit(12){like_count,comments_count,timestamp,media_type,media_product_type,view_count,permalink}"
n=0; peak=0
for u in todo:
    if u in done or u in team: continue
    if n>=N: break
    r,h=g(ig,fields=f"business_discovery.username({u}){{{F}}}"); n+=1
    use=json.loads(h.get("x-app-usage") or h.get("X-App-Usage") or "{}"); peak=max(peak,max(use.values() or [0]))
    done[u]=r.get("business_discovery") or {"unreadable":r.get("error","")}
    if n%25==0: json.dump(done,open(OUT,"w")); print(n,"done, usage",use,flush=True)
    if peak>=70: print("stopping: usage at",use); break
    time.sleep(1.2)
json.dump(done,open(OUT,"w"))
ok=sum(1 for v in done.values() if "unreadable" not in v); print("looked up",n,"| total stored",len(done),"| readable",ok,"| peak usage %",peak)
