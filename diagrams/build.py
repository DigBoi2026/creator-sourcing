import math
def esc(s): return s.replace("&","&amp;").replace("<","&lt;")
def box(x,y,w,h,lines,cls="bx"):
    o=f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
    n=len(lines); y0=y+h/2-(n-1)*7.5+4
    for i,l in enumerate(lines):
        o+=f'<text x="{x+w/2}" y="{y0+i*15:.1f}" text-anchor="middle"{" class=\"b\"" if i==0 else ""}>{esc(l)}</text>'
    return o+'</g>'
def line(pts,label=None,lx=None,ly=None,dash=False,anchor="middle"):
    p=" ".join(f"{a},{b}" for a,b in pts)
    (x1,y1),(x2,y2)=pts[-2],pts[-1]; a=math.atan2(y2-y1,x2-x1); s=8
    h=[(x2,y2),(x2-s*math.cos(a-.4),y2-s*math.sin(a-.4)),(x2-s*math.cos(a+.4),y2-s*math.sin(a+.4))]
    o=f'<polyline class="ln{" dash" if dash else ""}" points="{p}"/><polygon class="hd" points="{" ".join(f"{u:.1f},{v:.1f}" for u,v in h)}"/>'
    if label: o+=f'<text class="lb" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(label)}</text>'
    return o
def svg(w,h,label,body): return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" style="min-width:{int(w*0.72)}px">{body}</svg>'

# 1 pipeline
b=""; X=lambda i:20+i*218
r1=[(["Partner lists","accounts our","partners follow"],"bx"),(["To-do list","4,649 handles"],"bx"),(["Official lookup","free, about 110","per two hours"],"hi"),(["Raw answers","followers, bio,","latest 12 posts"],"bx"),(["Labelling","applies the","set rules"],"bx")]
r2=[(["Results sheet","one row per","account"],"bx"),(["Hand check","overseas and","off-niche removed"],"bx"),(["Review page","Yes, Maybe or No","per account"],"hi"),(["Your decision","the shortlist"],"bx"),(["Tracker, outreach","not started"],"ghost")]
for i,(l,c) in enumerate(r1): b+=box(X(i),30,128,64,l,c)
for i,(l,c) in enumerate(r2): b+=box(X(i),220,128,64,l,c)
for i,l in enumerate(["paid once","next handle","replies","each stretch"]): b+=line([(X(i)+128,62),(X(i+1)-2,62)],l,X(i)+173,54)
for i,l in enumerate(["new rows read","builds","you mark","on your OK"]): b+=line([(X(i)+128,252),(X(i+1)-2,252)],l,X(i)+173,244,dash=(i==3))
b+=line([(X(4)+64,94),(X(4)+64,157),(84,157),(84,218)],"writes",520,149)
d1=svg(1040,310,"Data moves from partners' following lists through the free lookup, labelling and a hand check to the review page.",b)

# 2 sorting
b=box(60,20,330,36,["An account from the to-do list"])
gs=[(90,["Can the lookup read it?","business and creator accounts only"],["Unreadable","about 14% of the list"]),(170,["Australian, going by the bio?"],["Excluded","overseas"]),(250,["80k followers or fewer,","with 4 or more reels in the latest 12?"],["Not judged","too big, or too few reels"])]
py=56
for y,l,e in gs:
    b+=line([(225,py),(225,y-2)],"yes" if py>60 else None,236,y-10,anchor="start"); b+=box(60,y,330,44,l); b+=box(520,y,220,44,e,"out"); b+=line([(390,y+22),(518,y+22)],"no",455,y+14); py=y+44
b+=line([(225,294),(225,317),(200,317),(200,338)],"yes: both tests run",236,311,anchor="start")
b+=line([(225,317),(600,317),(600,338)])
b+=box(20,340,360,74,["Set A test","15k followers or fewer, 2+ reels over 40k,","best reel at least 20 times followers"])
b+=box(420,340,360,74,["Set B test","typical reel 10k+ and half of followers,","2+ reels a week, a reel in the last 45 days"])
b+=line([(75,414),(75,468)],"passes",83,446,anchor="start")+box(20,470,110,44,["A core"],"hi")
b+=line([(265,414),(265,468)],"fails",273,446,anchor="start")+box(150,470,230,60,["Wildcard test","up to 25k followers and","one long-shot sign"])
b+=line([(265,530),(265,568)],"passes",273,554,anchor="start")+box(150,570,230,36,["A wildcard"],"hi")
b+=line([(475,414),(475,468)],"passes",483,446,anchor="start")+box(420,470,110,44,["B"],"hi")
b+=line([(665,414),(665,468)],"misses one",673,446,anchor="start")+box(550,470,230,60,["Near B","misses exactly one test,","typical reel 5k or more"],"out")
d2=svg(800,620,"Each account passes three gates, then is tested for set A and set B separately.",b)

# 3 sources
b=box(20,20,270,60,["Hashtag reels","paid; about half are businesses"])+box(20,120,270,60,["Partners' following lists (set C)","free lookup; on-niche; main source"])+box(20,220,270,60,["Meta creator marketplace (set E)","searched by hand; not run yet"],"ghost")
b+=box(410,105,170,90,["Same rules","applied to","every source"],"hi")
b+=box(700,56,180,64,["Set A","arbitrage creators","buy their content"])+box(700,180,180,64,["Set B","community sharers","buy their audience"])
b+=line([(290,50),(408,128)])+line([(290,150),(408,150)])+line([(290,250),(408,172)],dash=True)
b+=line([(580,135),(698,92)])+line([(580,165),(698,208)])
d3=svg(900,300,"Three sources feed the same rules, which sort accounts into set A and set B.",b)

# 4 loop
b=box(20,110,150,60,["Start a stretch","100 minutes"])+box(240,110,170,60,["Look up","one account"],"hi")+box(480,110,190,60,["Read allowance used","Meta reports it","on every reply"])+box(790,110,150,60,["Label, commit,","report finds"])
b+=line([(170,140),(238,140)])+line([(410,140),(478,140)])+line([(670,140),(788,140)],"after 100 min",729,132)
b+=line([(575,110),(575,75),(325,75),(325,108)],"under 55%: next account",450,67)
b+=box(480,230,190,44,["Wait","until it recovers"],"out")+line([(575,170),(575,228)],"55% or over",583,204,anchor="start")
b+=line([(480,252),(325,252),(325,172)])
b+=line([(865,110),(865,30),(95,30),(95,108)],"restart until the list is empty",480,22)
d4=svg(960,300,"The lookup loop checks Meta's allowance after every account and waits when it passes 55 percent.",b)

t=open("tpl.html").read()
for k,v in [("{{D1}}",d1),("{{D2}}",d2),("{{D3}}",d3),("{{D4}}",d4)]: t=t.replace(k,v)
open("index.html","w").write(t)
