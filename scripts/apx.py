import json, os, time, urllib.request, urllib.parse
API="https://api.apify.com/v2"
def _req(url, body=None, method=None):
    r=urllib.request.Request(url, data=body, method=method, headers={"Authorization":"Bearer "+os.environ["APIFY_API"],"Content-Type":"application/json"})
    for i in range(4):
        try: return json.load(urllib.request.urlopen(r, timeout=120))
        except Exception as e:
            if i==3: raise
            time.sleep(5*(i+1))
def used(): return _req(f"{API}/users/me/limits")["data"]["current"]["monthlyUsageUsd"]
def run(actor, inp, cap, out, wait=1500):
    if os.path.exists(out): return json.load(open(out))
    q=urllib.parse.urlencode({"maxTotalChargeUsd":max(cap,0.5)})
    run=_req(f"{API}/acts/{actor}/runs?{q}", json.dumps(inp).encode())["data"]
    t=time.time()
    while time.time()-t<wait:
        time.sleep(10); st=_req(f"{API}/actor-runs/{run['id']}")["data"]
        if st["status"] not in ("READY","RUNNING"): break
    items=[]; off=0
    while True:
        page=_req(f"{API}/datasets/{run['defaultDatasetId']}/items?clean=true&offset={off}&limit=1000")
        items+=page; off+=len(page)
        if len(page)<1000: break
    json.dump(items, open(out,"w"))
    print(actor, st["status"], "items", len(items), "usd", st.get("usageTotalUsd"), flush=True)
    return items
