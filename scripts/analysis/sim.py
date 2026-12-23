import numpy as np, json, sys
def run(N=150000, prev=0.05, p_lucky=0.01, p_unl=0.12, seed=0, alpha=0.8, window=None, fb=False):
    rng=np.random.default_rng(seed)
    f=np.exp(rng.uniform(np.log(200),np.log(30000),N))
    unl=rng.random(N)<prev
    med=np.exp(rng.normal(np.log(4000),0.9,N))*(f/3000)**0.3
    n=np.clip(rng.lognormal(np.log(30),0.7,N).astype(int),3,150)
    p=np.where(unl,p_unl,p_lucky)
    M=n.max()
    mask=np.arange(M)[None,:]<n[:,None]
    def reels(k):
        body=med[:,None]*np.exp(rng.normal(0,0.8,(N,k)))
        viral=rng.random((N,k))<p[:,None]
        mult=10*(1-rng.random((N,k)))**(-1/alpha)
        return np.where(viral,body*mult,body)
    v=np.where(mask,reels(M),0)
    if fb:  # hashtag-style counter: 30% of accounts cross-post to Facebook, plays inflated 1.2-2.5x
        infl=np.where(rng.random(N)<0.3,rng.uniform(1.2,2.5,N),1.0); v=v*infl[:,None]
    obs=v
    if window: # only the latest `window` reels are seen
        obs=np.where(np.arange(M)[None,:]<np.minimum(n,window)[:,None],v,0)
    nobs=np.minimum(n,window) if window else n
    srt=np.sort(np.where(obs>0,obs,np.nan),axis=1)
    omed=np.nanmedian(srt,axis=1)
    nxt=reels(3)   # the next three reels = what a seeded product reel would do
    return dict(f=f,unl=unl,obs=obs,omed=omed,nxt=nxt,med=med,nobs=nobs)
def spikes(d,ratio=20,floor=40000,own=5):
    o=d["obs"]; s=(o>=floor)&(o>=ratio*d["f"][:,None])
    if own: s&=(o>=own*d["omed"][:,None])
    return s.sum(1)
def report(name,flag,d):
    k=flag.sum()
    if k==0: return dict(rule=name,flagged=0)
    nx=d["nxt"][flag]
    return dict(rule=name,flagged_pct=round(100*k/len(flag),2),precision=round(100*d["unl"][flag].mean(),1),
        recall=round(100*(flag&d["unl"]).sum()/d["unl"].sum(),1),
        next_reel_median=int(np.median(nx)), p_next3_has_40k=round(100*(nx>=40000).any(1).mean(),1))
if __name__=="__main__":
    out={}
    d=run()
    base=dict(rule="everyone under 30k",flagged_pct=100,precision=round(100*d["unl"].mean(),1),recall=100,
        next_reel_median=int(np.median(d["nxt"])),p_next3_has_40k=round(100*(d["nxt"]>=40000).any(1).mean(),1))
    rows=[base]
    old=((d["obs"]>=40000).sum(1)>=2)
    rows.append(report("OLD: 2+ reels over 40k, any ratio",old,d))
    for r in (10,20,40):
        s=spikes(d,ratio=r)
        rows.append(report(f"NEW {r}x: 1-5 spikes",(s>=1)&(s<=5),d))
    s=spikes(d,20)
    rows.append(report("NEW 20x: exactly 1 spike (single hit)",s==1,d))
    rows.append(report("NEW 20x: 2-5 spikes (repeat)",(s>=2)&(s<=5),d))
    rows.append(report("NEW 20x: 6+ spikes (breaking out)",s>=6,d))
    s0=spikes(d,20,own=0)
    rows.append(report("NEW 20x without the 5x-own-typical test",(s0>=1)&(s0<=5),d))
    out["main"]=rows
    # followers split for single hits
    fs=[]
    for lo,hi in ((200,1000),(1000,5000),(5000,30000)):
        m=(d["f"]>=lo)&(d["f"]<hi)
        fs.append(dict(band=f"{lo}-{hi}",**{k:v for k,v in report("x",(s>=1)&(s<=5)&m,d).items() if k!="rule"}, recall_in_band=round(100*((s>=1)&m&d["unl"]).sum()/(m&d["unl"]).sum(),1)))
    out["by_followers"]=fs
    # window: only latest 12 reels visible
    dw=run(window=12); sw=spikes(dw,20)
    out["latest12_only"]=[report("NEW 20x 1-5, latest 12 reels only",(sw>=1)&(sw<=5),dw),report("repeat 2-5, latest 12 only",(sw>=2)&(sw<=5),dw)]
    out["repeat_share_latest12"]=round(100*((sw>=2).sum()/(sw>=1).sum()),1)
    out["repeat_share_full_year"]=round(100*((s>=2).sum()/(s>=1).sum()),1)
    # facebook inflation
    df=run(fb=True); sf=spikes(df,20); 
    out["fb_inflated"]=report("NEW 20x 1-5 with Facebook-inflated counts",(sf>=1)&(sf<=5),df)
    # sensitivity
    sens=[]
    for prev in (0.02,0.05,0.10):
        for pl in (0.005,0.01,0.02):
            for pu in (0.06,0.12,0.25):
                dd=run(N=60000,prev=prev,p_lucky=pl,p_unl=pu,seed=1); ss=spikes(dd,20)
                a=report("1",ss==1,dd); b=report("2-5",(ss>=2)&(ss<=5),dd)
                sens.append(dict(prev=prev,p_lucky=pl,p_unl=pu,single_prec=a.get("precision"),repeat_prec=b.get("precision"),repeat_recall=b.get("recall"),repeat_share=round(100*(ss>=2).sum()/max((ss>=1).sum(),1),1)))
    out["sens"]=sens
    # seeds
    sd=[]
    for seed in range(5):
        dd=run(N=60000,seed=10+seed); ss=spikes(dd,20)
        sd.append((report("",ss==1,dd)["precision"],report("",(ss>=2)&(ss<=5),dd)["precision"]))
    out["seed_spread_single_vs_repeat_precision"]=sd
    json.dump(out,open("sim_out.json","w"),indent=1)
    for r in out["main"]: print(r)
    print("by followers"); [print(" ",x) for x in fs]
    print("latest12",out["latest12_only"]); print("repeat share latest12",out["repeat_share_latest12"],"full",out["repeat_share_full_year"])
    print("fb",out["fb_inflated"]); print("seeds",sd)
    sp=[x["single_prec"] for x in sens]; rp=[x["repeat_prec"] for x in sens]
    print("sens single precision range",min(sp),max(sp),"repeat precision range",min(rp),max(rp))
    for x in sens: print(" ",x)
