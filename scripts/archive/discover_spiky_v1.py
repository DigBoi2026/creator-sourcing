#!/usr/bin/env python3
"""High-leverage, low-fame creator discovery (Australia). Reel-first funnel on Apify.

  python3 discover.py --replay DIR            # free: re-run the logic on saved scrapes
  python3 discover.py --live --tags a,b,c     # spends Apify credit (guarded by --reserve)

Stages: 1 source reels -> 2 free filters -> 3 profile lookup (1 item each)
        -> 4 reel scrape only where it can change the label -> 5 label + CSV.
State (seen.json, ledger.json) makes repeat runs skip accounts and drop dead sources.
"""
import argparse, csv, datetime as dt, json, os, re, statistics as st, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

CFG = dict(max_followers=50_000, min_views=40_000, min_ratio=20, max_age_days=365,
           active_days=90, reels_per_account=12, per_tag=40, recheck_days=30,
           like_hint=400)          # likes on a recent post that suggest a second spike
API = "https://api.apify.com/v2"
AU = re.compile(r"australia|aussie|\bqld\b|queensland|\bnsw\b|new south wales|\bvic\b|victoria\b|tasmania|\btas\b|"
                r"\bw\.?a\b|western australia|\bs\.?a\b|south australia|\bn\.?t\b|northern territory|\bact\b|"
                r"sydney|\bsyd\b|melbourne|brisbane|perth|adelaide|darwin|hobart|canberra|gold coast|sunshine coast|"
                r"townsville|cairns|newcastle|wollongong|geelong|toowoomba|pilbara|\.com\.au|\.au\b|\+61|🇦🇺", re.I)
FOREIGN = re.compile(r"🇺🇸|🇬🇧|🇫🇷|🇮🇳|🇳🇿|🇨🇦|\busa\b|florida|texas|california|france|india\b|england|\buk\b|germany|"
                     r"new zealand|canada|[؀-ۿऀ-ॿ]", re.I)

def now(): return dt.datetime.now(dt.timezone.utc)
def age_days(ts): return (now() - dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))).days
def load(p, d): return json.load(open(p)) if os.path.exists(p) else d

class Apify:
    def __init__(s, replay, state): s.replay, s.state, s.spent, s.items = replay, state, {}, {}
    def _req(s, url, body=None):
        r = urllib.request.Request(url, data=body, headers={"Authorization": "Bearer " + os.environ["APIFY_API"],
                                                           "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(r, timeout=600))
    def remaining(s):
        d = s._req(f"{API}/users/me/limits")["data"]
        return d["limits"]["maxMonthlyUsageUsd"] - d["current"]["monthlyUsageUsd"]
    def run(s, stage, actor, inp, cap, cache):
        if s.replay:
            p = os.path.join(s.replay, cache)
            data = [x for x in load(p, []) if not x.get("error")]
        else:
            q = urllib.parse.urlencode({"timeout": 540, "maxTotalChargeUsd": max(cap, 0.5), "clean": "true"})
            data = [x for x in s._req(f"{API}/acts/{actor}/run-sync-get-dataset-items?{q}", json.dumps(inp).encode())
                    if not x.get("error")]
            json.dump(data, open(os.path.join(s.state, cache), "w"))
        s.items[stage] = s.items.get(stage, 0) + len(data)
        return data

def ig_plays(x):  # the hashtag scraper adds Facebook plays to the Instagram count
    return (x.get("videoPlayCount") or 0) - (x.get("fbPlayCount") or 0)

def au_grade(bio, url, places):
    text = f"{bio or ''} {url or ''}"
    if FOREIGN.search(text) and not AU.search(text): return "foreign", 0
    sig = int(bool(AU.search(text)))
    geo = [p for p in places if p]
    au_geo = sum(1 for p in geo if AU.search(p))
    if geo and au_geo == 0 and not sig: return "foreign", 0
    sig += int(au_geo >= max(1, len(geo) / 2))
    return ("confirmed", 2) if sig == 2 else ("likely", 1) if sig == 1 else ("unknown", 0)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--replay"); a.add_argument("--live", action="store_true")
    a.add_argument("--tags", default="aussietradie,tradielifeaustralia,earthmovingaustralia")
    a.add_argument("--handles", default="", help="skip hashtag sourcing: screen these accounts directly (collaborators, tagged history, tracker)")
    a.add_argument("--state", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "state"))
    a.add_argument("--known", default="", help="comma list of handles already on the tracker")
    a.add_argument("--reserve", type=float, default=4.0, help="USD to leave untouched for the daily listener")
    a.add_argument("--budget", type=float, default=1.0, help="max USD for this run")
    a.add_argument("--full", action="store_true", help="reel-scrape every survivor, not only where it can change the label")
    o = a.parse_args()
    if not (o.replay or o.live): sys.exit("pass --replay DIR (free) or --live (spends credit)")
    os.makedirs(o.state, exist_ok=True)
    seen = load(os.path.join(o.state, "seen.json"), {})
    ledger = load(os.path.join(o.state, "ledger.json"), {})
    known = {h.strip().lstrip("@").lower() for h in o.known.split(",") if h.strip()}
    ap = Apify(o.replay, o.state)
    if o.live:
        left = ap.remaining()
        if left - o.budget < o.reserve:
            sys.exit(f"stopped: ${left:.2f} left on the Apify cap, run budget ${o.budget:.2f}, reserve ${o.reserve:.2f}")
    tags = [t for t in o.tags.split(",") if t]
    # drop sources that have been tried twice and never produced a find
    tags = [t for t in tags if not (ledger.get(t, {}).get("runs", 0) >= 2 and ledger[t].get("finds", 0) == 0)]

    # 1 source (skipped when handles are supplied: the funnel below does not care where accounts came from)
    handles = [h.strip().lstrip("@").lower() for h in o.handles.split(",") if h.strip()]
    src = [] if handles else ap.run("source", "apify~instagram-hashtag-scraper",
                 {"hashtags": tags, "resultsType": "reels", "resultsLimit": CFG["per_tag"]}, o.budget * 0.4, "s1_hashtag.json")
    # 2 free filters
    cand, drop = {}, {"not a reel": 0, "too old": 0, "under 40k IG plays": 0, "foreign geotag": 0, "known or seen": 0}
    for x in src:
        tag = (x.get("inputUrl") or "").rstrip("/").split("/")[-1]
        ledger.setdefault(tag, {"runs": 0, "items": 0, "finds": 0})
        u = (x.get("ownerUsername") or "").lower()
        if x.get("type") != "Video" or not x.get("videoPlayCount"): drop["not a reel"] += 1; continue
        if age_days(x["timestamp"]) > CFG["max_age_days"]: drop["too old"] += 1; continue
        if ig_plays(x) < CFG["min_views"]: drop["under 40k IG plays"] += 1; continue
        loc = x.get("locationName")
        if loc and not AU.search(loc) and FOREIGN.search(loc): drop["foreign geotag"] += 1; continue
        s = seen.get(u)
        if u in known or (s and (now() - dt.datetime.fromisoformat(s["at"])).days < CFG["recheck_days"]):
            drop["known or seen"] += 1; continue
        c = cand.setdefault(u, {"tags": set(), "reels": {}, "places": []})
        c["tags"].add(tag); c["places"].append(loc)
        c["reels"][x["shortCode"]] = (ig_plays(x), x["timestamp"][:10])
    for h in handles:
        if h not in known: cand[h] = {"tags": {"handles"}, "reels": {}, "places": []}
    if handles: tags = ["handles"]
    for t in tags: ledger.setdefault(t, {"runs": 0, "items": 0, "finds": 0}); ledger[t]["runs"] += 1
    for x in src:
        t = (x.get("inputUrl") or "").rstrip("/").split("/")[-1]; ledger[t]["items"] += 1

    # 3 profiles (one item each)
    profs = {p["username"].lower(): p for p in ap.run("profile", "apify~instagram-profile-scraper",
             {"usernames": sorted(cand)}, o.budget * 0.2, "s2_profiles.json") if p.get("username") in cand or p.get("username", "").lower() in cand}
    rows, need = [], []
    for u, c in cand.items():
        p = profs.get(u)
        if not p: continue
        f = p.get("followersCount") or 0
        own = [q for q in p.get("latestPosts", []) if (q.get("ownerUsername") or "").lower() == u]
        grade, _ = au_grade(p.get("biography"), p.get("externalUrl"), c["places"] + [q.get("locationName") for q in own])
        best = max((v for v, _ in c["reels"].values()), default=None)
        r = dict(handle=u, followers=f, australia=grade, source_tags="+".join(sorted(c["tags"])), reels=dict(c["reels"]),
                 bio=(p.get("biography") or "").replace("\n", " ")[:120], typical=None, scraped=False,
                 hint=sum(1 for q in own if (q.get("likesCount") or 0) >= CFG["like_hint"] and q["shortCode"] not in c["reels"]))
        seen[u] = {"at": now().isoformat(), "followers": f}
        if f == 0 or f > CFG["max_followers"] or grade in ("foreign", "unknown") or (best is not None and best < CFG["min_ratio"] * f):
            r["label"] = "rejected: " + ("followers" if f > CFG["max_followers"] or f == 0 else "not Australian" if grade in ("foreign", "unknown") else "ratio under 20x")
        else:
            # a reel scrape can only change the label if a second spike is plausible
            if o.full or best is None or r["hint"] or sum(1 for v, _ in c["reels"].values() if v >= CFG["min_ratio"] * f) >= 2: need.append(u)
        rows.append(r)

    # 4 reel scrape, only where needed
    leads = {}
    if need:
        since = (now() - dt.timedelta(days=CFG["max_age_days"])).strftime("%Y-%m-%d")
        for x in ap.run("reels", "apify~instagram-reel-scraper", {"username": need, "resultsLimit": CFG["reels_per_account"],
                        "skipPinnedPosts": True, "onlyPostsNewerThan": since}, o.budget * 0.4, "s3_reels.json"):
            u = (x.get("ownerUsername") or "").lower()
            r = next((r for r in rows if r["handle"] == u and u in need), None)   # collab reels owned by others are ignored
            if not r:
                if u and u not in cand and u not in known: leads[u] = leads.get(u, 0) + 1   # co-posting accounts: free leads for --handles
                continue
            if not x.get("videoPlayCount"): continue
            r["reels"][x["shortCode"]] = (x["videoPlayCount"], x["timestamp"][:10]); r["scraped"] = True
            r.setdefault("latest", []).append(x["videoPlayCount"])

    # 5 label
    for r in rows:
        if "label" in r: continue
        f = r["followers"]
        sp = sorted(((v, d) for v, d in r["reels"].values() if v >= CFG["min_views"] and v >= CFG["min_ratio"] * f), reverse=True)
        r["spikes"] = len(sp)
        if not sp: r["label"] = "rejected: ratio under 20x"; continue
        r["best"], r["latest_spike"] = sp[0][0], max(d for _, d in sp)
        r["ratio"] = round(sp[0][0] / f)
        r["typical"] = int(st.median(r["latest"])) if r.get("latest") else None
        active = age_days(r["latest_spike"] + "T00:00:00+00:00") <= CFG["active_days"]
        kind = "Breaking out (6+)" if len(sp) >= 6 else "Repeat (2-5)" if len(sp) >= 2 else "Single hit (watch list)"
        r["label"] = kind + (", active" if active else ", stale")
        for t in r["source_tags"].split("+"): ledger[t]["finds"] += 1
    order = {"Breaking": 0, "Repeat": 1, "Single": 2, "rejected:": 3}
    rows.sort(key=lambda r: (order[r["label"].split()[0]], "stale" in r["label"], -(r.get("ratio") or 0)))
    out = os.path.join(o.state, "candidates.csv")
    cols = ["handle", "label", "followers", "spikes", "best", "ratio", "latest_spike", "typical", "australia", "source_tags", "bio"]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    if not o.replay:
        json.dump(seen, open(os.path.join(o.state, "seen.json"), "w")); json.dump(ledger, open(os.path.join(o.state, "ledger.json"), "w"))
    print("items bought:", ap.items, "| free filters dropped:", drop)
    print("reel-scraped:", len(need), "of", sum(1 for r in rows if not r["label"].startswith("rejected")), "survivors")
    for r in rows:
        if not r["label"].startswith("rejected"):
            print(f'  {r["handle"]:<26} {r["label"]:<32} f={r["followers"]:>6} spikes={r["spikes"]} best={r["best"]:>8} x{r["ratio"]:<5} {r["latest_spike"]} AU={r["australia"]}')
    print("rejected:", {k: sum(1 for r in rows if r["label"] == k) for k in sorted({r["label"] for r in rows if r["label"].startswith("rejected")})})
    if leads: print("free leads (co-posted with a survivor):", ",".join(sorted(leads)))
    print("source ledger:", {t: v for t, v in ledger.items()})
    print("wrote", out)

if __name__ == "__main__": main()
