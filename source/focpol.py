"""focpol.py : a national-focus player with a weight for every kind of effect, for the focus advisor.
use(X) replaces FX.choose2 for policy 'wise': X = name -> -1..1 (weight times span**x). The worths are the mod's own live prices (% of GDP per year).
Version 2: after every trial Millennium Dawn's own yearly sums are made anew, so running income, costs and GDP are measured and not guessed"""
import zlib
import collections,json,re
import focusx,focsafe
from focusx import FX
COST=dict(infrastructure=10000,internet_station=5000,rail_terminal=4000,fossil_powerplant=9500,renewable_energy_infra=50000,nuclear_reactor=50000,energy_infrastructure=33000,industrial_infrastructure=36000,arms_factory=6000,dockyard=6000,fuel_silo=4000,offices=20000,agriculture_district=7000,microchip_plant=20000,composite_plant=20000,synthetic_refinery=20000)
# modifiers that money and GDP of the next week do not show: name -> (group, worth of 1.0 in % of GDP per year)
MOD={'productivity_growth_modifier':('grw',lambda p:p['pg']*.6),'country_productivity_growth_modifier':('grw',lambda p:3.0),
'production_speed_buildings_factor':('spd',lambda p:p['bg']/max(p['speed'],.3)*.5),'production_speed_industrial_complex_factor':('spd',lambda p:p['bg']/max(p['speed'],.3)*.15),'production_speed_offices_factor':('spd',lambda p:p['bg']/max(p['speed'],.3)*.12),'production_speed_infrastructure_factor':('spd',lambda p:p['bg']/max(p['speed'],.3)*.02),'production_speed_agriculture_district_factor':('spd',lambda p:p['bg']/max(p['speed'],.3)*.08),
'economic_cycles_cost_factor':('mis',lambda p:-.3*p['ppd']),'tax_rate_change_multiplier_modifier':('mis',lambda p:-.1*p['ppd']),'stability_weekly':('sta',lambda p:5000*p['sig']),'consumer_goods_factor':('cgf',lambda p:-p['bg']),'research_speed_factor':('res',lambda p:.9),
'local_resources_oil_factor':('mis',lambda p:.7),'local_resources_factor':('mis',lambda p:.7),'investment_cost_modifier':('mis',lambda p:-.1),'monthly_population':('mis',lambda p:.35),'energy_use_multiplier':('mis',lambda p:-2.0),'fossil_pp_energy_generation_modifier':('mis',lambda p:1.8),'global_building_slots_factor':('slo',lambda p:.05),'offices_worker_requirement_modifier':('mis',lambda p:-.7),'civ_facs_worker_requirement_modifier':('mis',lambda p:-.6)}
G=['mon','bal','gdp','civ','bld','slo','sta','ppo','ppm','spd','grw','cgf','res','mis','run','inf']
FF=['f_'+g for g in G]+['f_len','f_thr']
P={}   # named weight sets for foccmp.py
ANYSEED=0
W0={'bal': 0.565, 'bld': 0.503, 'cgf': 1.51, 'civ': 0.842, 'gdp': 0.45, 'grw': 1.55, 'inf': 0.502, 'mis': 1.94, 'mon': 0.754, 'ppm': 0.595, 'ppo': 1.94, 'res': 0.526, 'run': 0.502, 'slo': 1.2, 'spd': 1.85, 'sta': 1.28, 'len': 4.29, 'thr': -0.0342}  # base weights (multipliers), found by the designs
WT={};LEN=5;THR=0.0
def use(X=None,span=3.0,base=None):
    global WT,LEN,THR
    if isinstance(X,str):X,base=P[X]
    X=X or {};b=dict(W0);b.update(base or {});WT={g:b.get(g,1.0)*span**X.get('f_'+g,0.0) for g in G};LEN=max(1,min(10,round(b.get('len',5)+3*X.get('f_len',0.0))));THR=b.get('thr',.02)+.1*X.get('f_thr',0.0)
    FX.choose2=choose2;FX.polit=polit
SAFE=True
def polit(F,i):
    """focuses with war, land, government, alliance or army in them are never taken (focsafe.py)"""
    if not hasattr(F,'pol'):F.pol={}
    if i not in F.pol:F.pol[i]=bool(focsafe.why(F.X[i],F.evs,i)) if SAFE else bool(focusx.words(F.X[i]['rw'] if isinstance(F.X[i]['rw'],list) else [])&focusx.POLIT)
    return F.pol[i]
def upd(F):
    W=F.W;W.tmp.clear();W.root_scope=F.me
    for n in('worker_requirements_variable_gdpc_converging','ingame_update_setup'):
        if n in W.E:W.run(n,F.me)
    W.tmp.clear()
def look(F):
    W=F.W;me=F.me;v=me.v;upd(F);return dict(gdp=v['gdp_total'],bal=v.get('treasury_rate',0)*52,stab=W.stab(me),ppd=W.ppday(me),slots=me.ex['slots'],pr=v.get('overall_productivity',0),top=max(me.arr.get('influence_array_val') or [0.0])),{k:W.mod(me,k) for k in MOD},F.count()
YEAR=365;LAZY=False
SK=[0]
QUICK=False   # a reward that changes nothing the economy looks at needs no new sums
def sig(F):
    me=F.me;e=me.ex;v=dict(me.v)
    for k in('treasury','debt'):v.pop(k,None)
    return v,set(e['ideas']),dict(e['dyn']),dict(e['off']),set(e['techs']),e['slots'],e['stab'],dict(e['popu']),e['gov'],len(F.W.queue),[(dict(s.ex['b']),s.ex['extra'],dict(s.ex['dyn']),dict(s.v),s.ex['owner'] if 'owner' in s.ex else None) for s in e['states']],{k:list(z) for k,z in me.arr.items()}
def comp(F,L,C=()):
    """what a reward changes, tried in the simulator and taken back; kept for a year. L = single focuses, C = whole chains (target, focuses in order) that open each other"""
    D=F.dryc;d=F.W.day;L=[(i,(i,)) for i in L if i not in D or d-D[i][0]>=YEAR]+[((i,)+p,p) for i,p in C if (i,)+p not in D or d-D[(i,)+p][0]>=YEAR]
    if not L:return
    W=F.W;me=F.me;Q=F.snap()
    try:a0,m0,c0=look(F)
    except Exception as e:F.bad['base '+type(e).__name__+' '+str(e)[:50]]+=1;F.back(Q);return
    F.back(Q);lim=-max(.02*me.v['gdp_total'],.5*max(0.0,me.v.get('treasury',0)));S0=sig(F) if QUICK else None;debt0=me.v.get('debt',0)
    for key,p in L:
        r=None
        try:
            n0=F.net();pp=me.ex['pp'];T0=dict(me.ex['timed']);F.events=False;ok=True;cash=0.0
            for k in p:
                if len(p)>1 and not F.avail(k):ok=False;break
                n=me.v.get('treasury',0);m=F.net();F.finish(k);z=max(me.v.get('treasury',0)-n,F.net()-m);cash=min(cash,z)
                if len(p)>1 and z<lim:ok=False;break
            if ok:
                mon=F.net()-n0;dpp=me.ex['pp']-pp;new={a:z for a,z in me.ex['timed'].items() if a not in T0 or T0[a]!=z}
                if QUICK and not new and me.v.get('debt',0)==debt0 and sig(F)==S0:r={'mon':mon,'pp':dpp,'cash':cash,**{k:0.0 for k in a0},'m':{},'b':{}};SK[0]+=1;F.back(Q);D[key]=(d,r);continue
                a1,m1,c1=look(F);f=0.0;a2,m2=a1,m1
                if new:
                    for a in list(new):W.remidea(me,a)
                    a2,m2,_=look(F);f=max(0.0,min(1.0,sum(z-W.day for z in new.values())/len(new)/1460))
                r={'mon':mon,'pp':dpp,'cash':cash}
                for k in a0:r[k]=a2[k]-a0[k]+(a1[k]-a2[k])*f
                r['m']={k:z for k in MOD for z in (m2[k]-m0[k]+(m1[k]-m2[k])*f,) if abs(z)>1e-9};q=collections.Counter(c1);q.subtract(c0);r['b']={k:z for k,z in q.items() if z};r=json.loads(json.dumps(r))
        except Exception as e:r=None;F.bad['dry '+type(e).__name__+' '+str(e)[:40]]+=1
        # a focus that changes nothing is looked at again after ten years, one that cannot be tried after three
        F.back(Q);D[key]=(d+(730 if r is None else 3285 if LAZY and not r['m'] and not r['b'] and all(abs(z)<1e-6 for k,z in r.items() if k not in('m','b','pp','cash')) else 0),r)
def prices(F):
    W=F.W;me=F.me;v=me.v;W.tmp.clear();q=(W.reason,W.root_scope);W.root_scope=me;W.reason='mod';W.run('MDAE_read',me);t=W.tmp;p={k:float(t.get('mdt_'+k,0) or 0) for k in('pg','bg','speed','one','cw','ppd','sig')};W.reason,W.root_scope=q;W.tmp.clear()
    g=max(v['gdp_total'],.05);x=v.get('treasury_rate',0)*5200/g;p['g']=g;p['lam']=.15/(x*.2+1) if x>=0 else min(2.5,.15-.25*x);return p
def value(d,p):
    """worth of a reward in % of GDP per year, by group"""
    o=collections.Counter()
    if not d:return o
    g=p['g'];o['mon']=d['mon']/g*100*.15*p['lam'];o['bal']=d['bal']/g*100*p['lam'];o['gdp']=d['gdp']/g*100*.15;o['sta']=d['stab']*100*p['sig'];o['ppo']=d['pp']*.00183*p['ppd'];o['ppm']=d['ppd']*p['ppd'];o['res']+=d['slots']*.25;o['inf']=-.04*d.get('top',0.0)
    for b,n in d['b'].items():
        if b=='extra':o['slo']+=n*.01
        elif b=='industrial_complex':o['civ']+=n*p['cw']
        elif b in COST:o['bld']+=n*COST[b]/1460/max(p['speed'],.3)*p['cw']*p['one']
    for k,z in d['m'].items():
        q,f=MOD[k];o[q]+=z*f(p)
    return o
def names(b,o):
    for k,_,z in b or ():
        if isinstance(z,list):names(z,o)
        elif isinstance(z,str):o.add(z)
        if isinstance(k,str) and z is None:o.add(k)
    return o
INFO={}
def extend(F):
    """conditions of the kind 'focus X is done' count as prerequisites; and for every focus the names in its conditions and in its reward"""
    X={}
    for i,x in F.X.items():
        g=[]
        for k,_,z in x['av'] or ():
            if k=='has_completed_focus' and z in F.X:g.append([z])
            elif k in('OR','AND') and isinstance(z,list) and z and all(a=='has_completed_focus' for a,_,_ in z):g+=[[q for _,_,q in z if q in F.X]] if k=='OR' else [[q] for _,_,q in z if q in F.X]
        g=[q for q in g if q]
        X[i]=dict(x,pre=x['pre']+g) if g else x
        if i not in INFO:INFO[i]=(frozenset(names(x['av'] if isinstance(x['av'],list) else [],set())-{'yes','no'}),frozenset(names(x['rw'] if isinstance(x['rw'],list) else [],{i})-{'yes','no'}))
    F.X=X;F.ext=True
def order(F,p):
    """a chain in an order that respects the prerequisites"""
    o=[];s=set()
    while len(o)<len(p):
        n=[k for k in p if k not in s and all(not g or any(q in F.done or q in s for q in g) for g in F.X[k]['pre'])]
        if not n:return None
        n.sort();o.append(n[0]);s.add(n[0])
    return tuple(o)
def choose2(F,gd=False):
    if not getattr(F,'ext',False):extend(F)
    v=F.me.v;g=v['gdp_total'];T=max(0.0,v.get('treasury',0));memo={};A={};C={};pol=F.polit;av={}
    def avail(k):
        if k not in av:av[k]=F.avail(k)
        return av[k]
    for i in F.X:
        if F.free(i) and not pol(i):
            p=F.path(i,memo,())
            if not p or len(p)>LEN or any(pol(k) for k in p):continue
            no=[k for k in p if not avail(k)]
            if not no:A[i]=p
            elif len(p)>1 and all(any(INFO[k][0]&INFO[q][1] for q in p if q!=k) for k in no):
                o=order(F,p)
                if o and avail(o[0]):C[i]=o
    top0=max(F.me.arr.get('influence_array_val') or [0.0])
    comp(F,sorted({k for p in A.values() for k in p}),sorted(C.items()));pc=prices(F);V={};lim=-max(.02*g,.5*T);run=lambda p:WT['run']*sum(F.X[k]['cost'] for k in p)*7*.00183*pc['ppd'];worth=lambda d:sum(z*WT[a] for a,z in value(d,pc).items())
    for k in {k for p in A.values() for k in p}:
        d=F.dryc[k][1] if k in F.dryc else None;V[k]=None if d and (d['cash']<lim or d.get('top',0)>.2 and top0+d['top']>45) else worth(d)-run((k,)) if d else -run((k,))
    best=(THR,None)
    for i,p in A.items():
        if any(V[k] is None for k in p):continue
        s=sum(V[k] for k in p)/sum(F.X[k]['cost'] for k in p)*5
        if s>best[0]:
            r=[k for k in p if F.pre(k)]
            if r:best=(s,max(r,key=lambda k:V[k]/F.X[k]['cost']))
    for i,p in C.items():
        d=F.dryc.get((i,)+p,(0,None))[1]
        if d:
            s=(worth(d)-run(p))/sum(F.X[k]['cost'] for k in p)*5
            if s>best[0]:best=(s,p[0])
    F.picked=getattr(F,'picked',[])
    if best[1]:F.picked.append((best[1],round(best[0],3)))
    return best[1]
P['new']=({},None)
# ---- a fixed order, as the mod shows it: the first focus of the list that can be started
LISTS={}
def uselist(L,hold=None):
    """L: focus tree -> focuses in order; hold: no focus while 1000 Political Power are worth more than this to the mod"""
    LISTS.clear();LISTS.update(L)
    def ch(F,gd=False):
        if hold is not None and F.me.v.get('MDAE_pp_worth',0)>hold:return None
        for i in LISTS.get(F.tree['id'],()):
            if i in F.X and F.free(i) and F.pre(i) and F.avail(i):return i
        return None
    FX.choose2=ch

def usemix(L,k,X,span=3.0,base=None,head=False):
    """L: focus tree -> focuses. head=False: the first k focuses follow the list, the later ones are chosen by the weights X; head=True: the other way round"""
    use(X,span,base);LISTS.clear();LISTS.update(L)
    def ls(F):
        for i in LISTS.get(F.tree['id'],()):
            if i in F.X and F.free(i) and F.pre(i) and F.avail(i):return i
    def ch(F,gd=False):
        n=sum(z[0]!='(' for _,z in F.log)
        if (n<k)!=head:return ls(F) or choose2(F,gd)
        return choose2(F,gd) or ls(F)
    FX.choose2=ch

PN={}
def panelnames(root):
    """number of a focus -> the focus whose name the panel shows"""
    if root not in PN:
        import re
        t=open(root+'/common/scripted_localisation/MDAE_scripted_localisation.txt',encoding='utf-8-sig').read();d={int(a):b[10:] if b.startswith('MDAE_name_') else b for a,b in re.findall(r'MDAE_focus = (\d+) \} \}\s*localization_key = (\S+)',t) if int(a)};d['all']=set(d.values());PN[root]=d
    return PN[root]
def usepanel(own=False):
    """the player takes the focus that the panel of the mod names (gen10h.py). When it names none: nothing, or with own=True the focus that the player of version 1.1 would take, or with own='any' any focus that can start"""
    old=FX.choose2
    def ch(F,gd=False):
        W=F.W;me=F.me;q=(W.reason,W.root_scope);W.tmp.clear();W.root_scope=me;W.reason='mod';W.run('MDAE_focus_advice',me);W.reason,W.root_scope=q;W.tmp.clear();i=me.v.get('MDAE_focus',0)
        # the name that the panel shows for the number; it must also be the only one of the mod's focuses that shines (Millennium Dawn lights a few of its own: tasks of the British royal family, parties of the Dutch coalition)
        N=panelnames(W.modroot);n=N.get(int(i));l=sorted(z for z in F.lit if z in N['all'])
        if l!=([n] if i else []):F.bad['number %s is %s, but these shine: %s'%(i,n,l)]+=1
        if not i and own=='any':
            # a player with plans of his own: when the panel names nothing he takes any focus that can start, his own branch first
            c=[k for k in F.X if F.free(k) and F.pre(k) and F.avail(k)]
            return max(c,key=lambda k:(any(q in F.done for g in F.X[k]['pre'] for q in g if q),zlib.crc32((k+str(ANYSEED)).encode()))) if c else None
        if not i:return old(F,gd) if own else None
        if not n:return None
        i=n
        if F.free(i) and F.pre(i) and F.avail(i):return i
        F.bad['advice cannot be started: '+i]+=1;return None
    FX.choose2=ch
