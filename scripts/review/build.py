# Run from this folder: python3 build.py
import csv,json,re,collections
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
D=R+'data/'
def rd(f): return list(csv.DictReader(open(D+f)))
def bio(s):
    s=re.sub(r'\S+@\S+\.\S+','',s or ''); s=re.sub(r'(\+?\d[\d\s().-]{7,}\d)','',s); s=re.sub(r'\s+',' ',s).strip()
    return s[:120]+('…' if len(s)>120 else '')
def num(x):
    try: return int(float(x))
    except: return None
def fl(x):
    try: return float(x)
    except: return None
FOREIGN={'baumart.co.at':'Austria','kylejay_carpentry_':'Redditch, England','varglassandmetals':'New York, USA','lawncare4ulandscaping':'Southern California, USA','calthechippy':'Wales','whitepointerboatsnz':'New Zealand','ruggedramadventures':'New Zealand','carpenter_caleb_':'New Zealand','sonofacarpenter7':'the USA, going by the bio (not confirmed)','rocking_j_construction_':'the USA, going by the bio (not confirmed)','riverridgesawmill':'the USA, going by the bio (not confirmed)','impactpolyhammers':'the USA, going by the bio (not confirmed)','eurospec_pov':'the USA, going by the bio (not confirmed)','garagedesigneu':'Finland','baggerbetrieb_wolfgang.ebner':'Germany','usuisetsubi':'Japan','bell.construction':'Oregon, USA','hal_e___':'Wellington, NZ','lex_mossie':'Rotterdam','ianwannemacher':'Ohio, USA','mk.vi_mk.vi':'London','troy_tonking_52':'South Africa','gd.mills':'Edinburgh','gordonbot':'Ontario, Canada','ada_thesparky':'Los Angeles, USA','thedublinsparky':'Dublin','habitat.tuinen':'the Netherlands','vpcarpentryandinteriors':'the UK','woodnworks':'North Carolina, USA','keelscarpentry':'Ireland','noslacknz':'New Zealand','inter_racial_plumbing':'the USA','cornerstone_builds':'Auckland, NZ','cdouglasmasonry':'Scotland'}
OFF={'lowbrainwave':'a music act','blaktancoffee':'a cafe','a2_systems':'coin displays','fighting.fathers':'family-court advocacy','street_mba_':'business interviews','jess_tsigros':'running and books','manisfiveofficial_':'a band','clb.wtf':'comedy','severinmoscow':'no trade link','justspicer_':'self-improvement','gilad.kio':'music','esh_esh_eshaay':'comedy','shamilatina':'no trade link','thedopamine_drop':'quotes page','thestubbz':'no trade link','reesefamilypodcast':'a podcast','costtura.co':'fashion label','_by.anderson':'fashion label','arthursmilkbar':'a cafe','knoxford':'car dealership','official_blueant':'audio electronics brand','the.livrose':'lifestyle, no trade link','dakota_breathes':'breathwork, no trade link','thesandoman':'food','chickenparmachamp':'food','zaine_zaine_':'music'}
acc=collections.OrderedDict()
def get(h):
    return acc.setdefault(h,{'h':h,'sets':[],'why':[],'picked':False,'new':False})
def src(fb,free=False):
    if not fb: return 'Hashtag or keyword search'
    return 'Followed by '+', '.join('@'+x.strip() for x in re.split(r'[;,|]\s*',fb) if x.strip())
LOC={'confirmed':'Confirmed','likely':'Likely','unknown':'Not confirmed','check':'Not confirmed'}
for r in rd('set-a.csv'):
    a=get(r['handle']); a['sets'].append('A core' if r['tier']=='Core' else 'A wildcard')
    if r['tier']!='Core': a['why'].append(r['why'])
    a.update(f=num(r['followers']),typ=num(r['typical_reel']),big=r['reels_over_40k'],best=num(r['best']),wk=fl(r['posts_per_week']),trade=r['trade']=='True',biz=r['business']=='True',src=src(r['followed_by']),loc=LOC[r['australia']],bio=bio(r['bio']))
for r in rd('set-b.csv'):
    a=get(r['handle']); a['sets'].append('B core' if r['tier']=='Core' else 'Near B')
    if r['tier']!='Core': a['why'].append('Near B: '+r['why'])
    a.update(f=num(r['followers']),typ=num(r['typical_reel']),big=r['reels_over_40k'],wk=fl(r['posts_per_week']),trade=r['trade']=='True',biz=r['business']=='True',src=src(r['followed_by']),loc=LOC[r['australia']],bio=bio(r['bio']))
    a.setdefault('best',None)
free=rd('set-c-free-lookup.csv'); bylow={r['handle']:r for r in free}
for r in free:
    if r['label']=='none': continue
    a=get(r['handle']); a['new']=True
    if r['handle'] in FOREIGN:
        a['sets']=['Excluded']; a['why']=['Passed the numbers but based in '+FOREIGN[r['handle']]]
    elif r['handle'] in OFF:
        a['sets']=['Excluded']; a['why']=['Passed the numbers but off-niche ('+OFF[r['handle']]+'), location not confirmed']
    else:
        for s in r['label'].split(' + '):
            a['sets'].append({'A core':'A core','A wildcard':'A wildcard','B':'B core'}[s])
        if r['why']: a['why'].append(r['why'])
    a.update(f=num(r['followers']),typ=num(r['typical_reel']),big=r['reels_over_40k'],best=num(r['best']),wk=fl(r['posts_per_week']),trade=r['trade']=='True',biz=None,src=src(r['followed_by']),loc=FOREIGN.get(r['handle']) or LOC[r['australia']],bio=bio(r['bio']))
# recommended picks + notes from REVIEW.md
picks={'lawto_diggin':'Already a Steelwrist ambassador: any conflict?','uppercut_civil':'Person or company behind the account?','her_engineering.machining':'No reel in the last 30 days: still active?','riverinahorizontalboring':'Does a mat or cover fit boring work?','bearearthsolutions':'Typical reel is small: content play only','pride_earthworx':'Confirm location. Posts rarely.','jadaminiformwork':'Formwork, not machinery: product fit?','_hudsoncc':'No reel in the last 30 days: still active?','blackbird.bg':'Carpentry: product fit?','wynnum.engines':'A workshop business, not a person'}
missing=[h for h in picks if h not in acc]
for h,n in picks.items():
    if h in acc: acc[h]['picked']=True; acc[h]['note']=n
# outside the rules
outside=[('mining.australia',65108,24800,'Followed by four partners, incl. @diggerblondie','Typical reel under half of followers'),
('mowlikeagirl',17389,54600,'Hashtag or keyword search','Posts 1.9 a week, just under the set B bar. Lawn care.'),
('gorillafencingcairns',26152,120700,'Followed by @thedirtcartel, @tradie.dad','No reel in the last 30 days'),
('starbuckexcavation',62459,29300,'Followed by three partners','Only 6 recent reels'),
('heavydiesel.mum',10436,9000,'Hashtag or keyword search','Posts under once a week'),
('concretepetee',37718,190966,'Followed by @embe_hire_healsjack_','Over the set A follower limit and posts too rarely for set B. Location not checked.'),
('justinjmeyer',30916,58055,'Followed by @embe_hire_healsjack_','Over the set A follower limit, no set B label. Location not checked.'),
('eddiemarshallexcavations',28242,34900,'Followed by @embe_hire_healsjack_','Over the set A follower limit, no set B label. Location not checked.'),
('venald_retaining_walls',5584,31244,'Followed by @earthworkshub','Strong typical reel but no reel over the hit bar. Location not checked.'),
('diggingthrudadstunes',49922,112462,'Followed by @thedirtcartel','Over the set A follower limit, no set B label. Niche and location not checked.'),
('eliteexcavationco',1855,19693,'Followed by @embe_hire_healsjack_','Strong typical reel but no reel over the hit bar. Location not checked.')]
for h,f,t,s,w in outside:
    if h in acc and acc[h]['sets'] and acc[h]['sets']!=['Near B']: continue
    a=get(h); fr=bylow.get(h,{})
    a['sets']=['Outside rules']; a['why']=[w]
    a.update(f=f,typ=t,big=fr.get('reels_over_40k') or a.get('big') or '',best=num(fr.get('best')) if fr else a.get('best'),wk=fl(fr.get('posts_per_week')) if fr else a.get('wk'),trade=True,biz=a.get('biz'),src=s,loc=a.get('loc','Not confirmed'),bio=a.get('bio') or bio(fr.get('bio','')),new=h in bylow)
for h,w in [('hollzthebuilder','UK-based (England flag in bio)'),('elijahsgotwood','Australian living in the US')]:
    a=get(h); a['sets']=['Excluded']; a['why']=[w]
    for k in ('f','typ','best','wk'): a.setdefault(k,None)
    a.setdefault('big',''); a.setdefault('trade',True); a.setdefault('biz',None); a.setdefault('src','Followed by partners'); a['loc']='Overseas'; a.setdefault('bio','')
DONE=format(len(json.load(open(R+'lookup/graph_lookup.json'))),',')
rows=list(acc.values())
for a in rows: a['why']='; '.join(dict.fromkeys(a['why']))
print(len(rows),'missing picks',missing,collections.Counter(s for a in rows for s in a['sets']))
lookups=sum(1 for _ in free)  # labelled readable
html=open('tpl.html').read().replace('/*DATA*/',json.dumps(rows,ensure_ascii=False).replace('</','<\\/'))
open(R+'review/index.html','w').write(html)

# full list of everything captured, for the handoff
import csv as _c
ORDER=['A core','A wildcard','B core','Near B','Outside rules','Excluded']
def _k(a): return (min(ORDER.index(x) for x in a['sets']) if a['sets'] else 9, -(a.get('typ') or 0))
cap=sorted(rows,key=_k)
w=_c.writer(open(D+'captured-all.csv','w',newline=''))
w.writerow(['handle','link','sets','why','followers','typical_reel','reels_over_40k','best_reel','reels_per_week','trade','source','location','recommended','bio'])
for a in cap: w.writerow([a['h'],'https://www.instagram.com/'+a['h']+'/',' + '.join(a['sets']),a['why'],a.get('f'),a.get('typ'),a.get('big'),a.get('best'),a.get('wk'),a.get('trade'),a.get('src'),a.get('loc'),'yes' if a['picked'] else '',a.get('bio')])
def n(x): return '' if x is None else f'{x:,}' if isinstance(x,int) else str(x)
out=['# Everything captured so far','',f'{len(cap)} accounts that passed the numbers or were set aside for a stated reason, as at 29 December 2026 ({DONE} of 4,649 partner-followed accounts checked).','Nobody here has been contacted or added to the tracker. The same list is in `data/captured-all.csv` with bios and links.','','An account that passes both tests appears once, under its first group, with both sets named.','']
for g in ORDER:
    grp=[a for a in cap if a['sets'] and ORDER[min(ORDER.index(x) for x in a['sets'])]==g]
    out+=[f'## {g} ({len(grp)})','','| Account | Sets | Followers | Typical reel | Reels over 40k | Best reel | Reels a week | Location | Source | Note |','|---|---|---|---|---|---|---|---|---|---|']
    for a in grp: out.append(f"| [@{a['h']}](https://www.instagram.com/{a['h']}/) | {' + '.join(a['sets'])} | {n(a.get('f'))} | {n(a.get('typ'))} | {a.get('big') or ''} | {n(a.get('best'))} | {n(a.get('wk'))} | {a.get('loc') or ''} | {(a.get('src') or '').replace('|','/')} | {(a['why'] or '').replace('|','/')}{' (recommended earlier)' if a['picked'] else ''} |")
    out.append('')
open(R+'CAPTURED.md','w').write('\n'.join(out))
