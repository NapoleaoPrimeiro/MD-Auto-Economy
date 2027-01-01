"""focusx.py: focussim plus (1) the events that start on their own every month, week or day, for all countries and for each one, (2) the few modifiers of the countries the simulator did not use,
(3) policy 'careful': a player who looks at the price first. A focus or a short chain of focuses is taken when what it gives (money, buildings) is worth it and the country can pay it"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,re,glob,json,time,pickle,collections
SP=HERE;sys.path.insert(0,SP)
from pdx import parse,Fr,Scope
import random
import focussim
from focussim import Focus
def onact(root):
    p=SP+'onact_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the line below
    A=collections.defaultdict(list)
    for f in sorted(glob.glob(root+'/common/on_actions/*.txt')):
        t=parse(open(f,encoding='utf-8-sig',errors='replace').read());c={k:v for k,_,v in t if k and k[0]=='@'}
        for k,_,b in t:
            if k!='on_actions':continue
            for a,_,x in b:
                m=re.match(r'on_(daily|weekly|monthly)(_[A-Z]{3})?$',a)
                if m and isinstance(x,list):
                    for q,_,y in x:
                        if q=='random_events' or (q=='effect' and m[2]):A[a].append((q,y,c,os.path.basename(f)))
    pickle.dump(dict(A),open(p,'wb'));return dict(A)
PRICE=dict(industrial_complex=7.5,offices=6.5,agriculture_district=3.75,infrastructure=1.75,internet_station=3,rail_terminal=2,fossil_powerplant=2,renewable_energy_infra=4,nuclear_reactor=20,microchip_plant=8,composite_plant=8,synthetic_refinery=3,energy_infrastructure=3,industrial_infrastructure=3,arms_factory=1,dockyard=1,extra=.5)
# policy 'wise2': what +100% of a modifier is worth, in % of GDP per year (the same scale the mod uses for its own moves)
VAL=dict(tax_gain_multiplier_modifier=18,production_speed_buildings_factor=8,productivity_growth_modifier=4,country_productivity_growth_modifier=4,population_tax_income_multiplier_modifier=10,corporate_tax_income_multiplier_modifier=2,bureaucracy_cost_multiplier_modifier=-3,police_cost_multiplier_modifier=-2,education_cost_multiplier_modifier=-3,social_cost_multiplier_modifier=-4,health_cost_multiplier_modifier=-3,personnel_cost_multiplier_modifier=-2,
 civilian_factories_productivity=15,offices_productivity=15,agricolture_productivity_modifier=6,political_power_factor=5,political_power_gain=2.5,political_power_cost=-2.5,stability_factor=8,stability_weekly=400,consumer_goods_factor=-10,production_speed_infrastructure_factor=.5,production_speed_offices_factor=1.5,production_speed_industrial_complex_factor=1.5,research_speed_factor=3,interest_rate_multiplier_modifier=-.15,corruption_cost_factor=-.7,economic_cycles_cost_factor=-.5,tax_rate_change_multiplier_modifier=-1.5,local_resources_oil_factor=.5,investment_cost_modifier=-.5)
LOCKS=('BRA_idea_crippled_currency_one','BRA_idea_crippled_currency_two')
# focuses with these effects change borders, wars or who rules: the guide never recommends them
POLIT={'create_wargoal','declare_war_on','annex_country','puppet','start_civil_war','set_politics','transfer_state','transfer_state_to','leave_faction','NATO_leave','set_autonomy','change_ruling_party_effect','add_to_faction','white_peace','disable_elections','remove_building','add_state_core','drop_cosmetic_tag','set_cosmetic_tag','end_puppet','create_faction_from_template','every_other_country_declare_war'}
def words(b,s=None):
    s=set() if s is None else s
    for a,_,z in b or []:
        s.add(a)
        if isinstance(z,list):words(z,s)
    return s
GUIDE={}   # focus tree -> list of focuses in order, policy 'list'
class FX(Focus):
    def __init__(F,W,policy,weekly,events=True,extra=True,**k):
        super().__init__(W,policy,weekly,**k);F.events=events;F.dryc={};F.ran=collections.Counter();t='_'+W.main.ex['origtag'];A=onact(W.root) if events else {}
        F.act={p:[(q,W.eff(y,{**W.consts,**c}) if q=='effect' else y,c) for a in('on_'+p,'on_'+p+t) for q,y,c,f in A.get(a,[])] for p in('daily','weekly','monthly')}
        F.nextm=30;F.lost=collections.Counter()
        if extra:
            pd,st,co,pr,fh=W.ppday,W.stab,W.cost,W.produced,W.fuelhour
            W.ppday=lambda s:pd(s)-W.mod(s,'political_power_cost')
            def stab(s):
                r=st(s)
                if s.ex.get('_st'):return r
                return max(0.0,min(1.0,r+W.mod(s,'party_popularity_stability_factor')*s.ex['popu'].get(s.ex['gov'],0.4)))
            W.stab=stab
            W.cost=lambda s,b:co(s,b)*max(.1,1+W.mod(s.ex['owner'],'production_cost_buildings_factor')+W.mod(s.ex['owner'],f'production_cost_{b}_factor'))
            W.produced=lambda s,r:pr(s,r)+(W.mod(s,'country_resource_'+r) if s is not None and s.kind=='c' and r not in('microchips','composites') else 0.0)
            W.fuelhour=lambda s:fh(s)+W.mod(s,'base_fuel_gain')*W.mod(s,'base_fuel_gain_factor')
        # what the mod's focus advice asks and does
        def prog(o,v,c):
            d={a:(p,z) for a,p,z in v};i=d['focus'][1];p,n=d['progress'];n=float(n)
            def t(f):
                x=1.0 if i in F.done else (1-F.left/max(1,round(F.X[i]['cost']*7)) if F.cur==i else 0.0)
                return x>n if p=='>' else x<n if p=='<' else x==n
            return t
        W.triggers['focus_progress']=prog;W.triggers['has_focus_tree']=lambda o,v,c:(lambda f:f.s is F.me and F.tree['id']==v);F.lit=set()
        W.triggers['has_shine_effect_on_focus']=lambda o,v,c:(lambda f:v in F.lit or F.cur==v)
        W.effects['activate_shine_on_focus']=lambda o,v,c:(lambda f:F.lit.add(v));W.effects['deactivate_shine_on_focus']=lambda o,v,c:(lambda f:F.lit.discard(v))
        F.extra=extra
        if extra:
            def rmb(o,v,c):
                d={a:z for a,_,z in v};b=d.get('type');n=W.val(d.get('level','1'),c)
                def h(f):
                    if f.s is not None and f.s.kind=='s':f.s.ex['b'][b]=max(0,f.s.ex['b'].get(b,0)-abs(int(n(f))));W.mdirty=True;F.lost[b]+=abs(int(n(f)))
                return h
            W.effects['remove_building']=rmb
            def own(o,v,c):
                if isinstance(v,str) and v.split('.')[0] in('PREV','THIS','ROOT','FROM'):   # owns_state = PREV
                    q=W.scopeof(v);return lambda f:f.s is not None and f.s.kind=='c' and q(f) in f.s.ex.get('states',())
                return lambda f:f.s is not None and f.s.kind=='c' and any(x.id==-int(float(v)) for x in f.s.ex.get('states',()))
            for k in('controls_state','owns_state','has_full_control_of_state'):W.triggers[k]=own
    MT=None
    def likely(F,e,fr):
        """how much more or less often this event comes in the present situation"""
        if not F.W.R.get('evw',True):return 1.0
        if F.MT is None:F.MT=focussim.mtth(F.W.root);F.MTC={}
        b=F.MT.get(e)
        if not b:return 1.0
        if e not in F.MTC:
            c={**F.W.consts,**F.evs[e][3]};L=[]
            for k,o,v in b:
                if k=='modifier':
                    tr=[z for z in v if z[0] not in('factor','add')];L.append((F.W.trig(tr,c) if tr else None,[(a,z) for a,_,z in v if a in('factor','add')]))
                elif k in('base','factor','add'):L.append((None,[('factor' if k=='base' else k,v)]))
            F.MTC[e]=(L,c)
        L,c=F.MTC[e];s=1.0
        for t,z in L:
            if t is None or t(fr):
                for a,x in z:s=s*F.num(x,c,fr) if a=='factor' else s+F.num(x,c,fr)
        return max(0.0,s)
    def fire(F,p):
        W=F.W
        for q,b,c in F.act[p]:
            if q=='effect':F.run(b);F.ran[p]+=1;continue
            fr=Fr(F.me);L=[]
            for k,_,e in b:
                w=F.num(k,c,fr)
                if e=='0':L.append((w,None));continue
                if e not in F.evs or e in F.once:continue
                tr=F.evs[e][2];W.tmp.clear();W.root_scope=F.me
                if e not in F.C:F.C[e]=W.trig(tr[0],{**W.consts,**F.evs[e][3]}) if tr else None
                try:
                    if F.C[e] is None or F.C[e](fr):L.append((w*F.likely(e,fr),e))
                except Exception as x:F.bad['event trigger '+type(x).__name__+' '+str(x)[:40]]+=1
            x=F.rng.random()*sum(w for w,_ in L)
            for w,e in L:
                x-=w
                if x<=0:
                    if e:F.run(lambda f,e=e:F.event(e,f))
                    break
    lasty=2000;YV=3.0
    def newyear(F,y):
        """the events of the year (00_yearly_effects.txt), AIDS in Africa and the two epidemics that reach every country"""
        W=F.W;n=f'trigger_year_{y}_events';t=F.me.ex['origtag'];r=F.rng.random
        if n in W.E:F.run(W.fx(n))
        if {'OAU_member','AU_member'}&set(F.me.ex['ideas']):F.run(W.fx('HIV_aids_monthly_mechanic'))
        if y==2009 and t!='MEX':F.queue.append((W.day+int(180+30*r()+60*r()),'pandemic_events.2'))
        if y==2020 and t!='CHI':F.queue.append((W.day+int(390+30*r()+90*r()),'COVID_events.4'))
    def daily(F):
        W=F.W
        if F.extra and W.day%7==0:
            s=W.mod(F.me,'stability_weekly')
            if s:F.me.ex['stab']=max(0.0,min(1.0,F.me.ex['stab']+s))
        if not F.events:return
        y=W.year+W.day//365
        if y!=F.lasty and W.R['clock']:F.lasty=y;F.newyear(y)
        for q in [q for q in F.queue if q[0]<=W.day]:F.queue.remove(q);F.run(lambda f,e=q[1]:F.event(e,f))
        F.fire('daily')
        if W.day%7==3:F.fire('weekly')
        if W.day>=F.nextm:F.nextm+=30.42;F.fire('monthly')
    # ---- the careful player
    def count(F):
        b=collections.Counter()
        for s in F.me.ex['states']:b.update(s.ex['b']);b['extra']+=s.ex['extra']
        for _,x,_ in F.W.queue:b[x]+=1
        b.update(F.me.ex['off']);return b
    SNAP=True   # True: test runs inside this process, with everything saved before and put back after (same results as with forks, much faster)
    KEEPW=frozenset('fdx _sh D E T src cE cT effects triggers engvar atvar engset skip hooks consts BCT _dx _ib _pa _sx _tu calls WEEKLY'.split());KEEPF=frozenset('X evs tree mx act C CE W me weekly dryc act pol'.split())
    def snap(F):
        W=F.W;seen=set();S=[];st=[{k:v for k,v in W.__dict__.items() if k not in F.KEEPW},{k:v for k,v in F.__dict__.items() if k not in F.KEEPF}]
        A=[(W.__dict__,dict(W.__dict__)),(F.__dict__,dict(F.__dict__))]
        while st:
            o=st.pop();t=o.__class__
            if t is float or t is str or t is int or t is bool or o is None:continue
            if id(o) in seen:continue
            seen.add(id(o))
            if isinstance(o,dict):
                S.append((0,o,dict(o)))
                for x in o.values():
                    if x.__class__ is not float:st.append(x)
            elif isinstance(o,list):
                S.append((1,o,o[:]));st+=[x for x in o if x.__class__ is not float]
            elif isinstance(o,(set,)):S.append((2,o,set(o)))
            elif t is tuple:st+=o
            elif isinstance(o,Scope):st+=[o.v,o.arr,o.flags,o.ex]
            elif isinstance(o,random.Random):S.append((3,o,o.getstate()))
            elif t.__name__=='FDI':A.append((o.__dict__,dict(o.__dict__)));st.append(o.__dict__)
        return A,S[2:],seen,st
    @staticmethod
    def back(Q):
        for o,c in Q[0]:
            if o!=c or len(o)!=len(c):o.clear();o.update(c)
        for k,o,c in Q[1]:
            if k==0:
                if o!=c or (len(o)<400 and list(o)!=list(c)):dict.clear(o);dict.update(o,c)
            elif k==1:
                if o!=c:o[:]=c
            elif k==2:
                if o!=c:o.clear();o.update(c)
            else:o.setstate(c)
    def dry(F,L):
        if not F.SNAP:return F.dry0(L)
        L=[i for i in L if i not in F.dryc or F.W.day-F.dryc[i][0]>=365]
        if not L:return
        Q=F.snap();nl=len(F.W.logs)
        for i in L:
            try:
                n=F.net();mv=lambda:sum(z*F.W.mod(F.me,k) for k,z in VAL.items())+6*(not any(i in F.me.ex['ideas'] for i in LOCKS));q0=mv();c=F.count();st=F.W.stab(F.me);pp=F.me.ex['pp'];F.events=False;F.finish(i);d=F.count();d.subtract(c)
                x=[F.net()-n,sum(PRICE.get(k,0)*z for k,z in d.items()),d['industrial_complex'],F.W.stab(F.me)-st,F.me.ex['pp']-pp,mv()-q0]
            except Exception:x=None
            F.back(Q);F.dryc[i]=(F.W.day,*(json.loads(json.dumps(x)) if x else (0.0,0.0,0,0.0,0.0,0.0)))
    def dry0(F,L):
        """money and buildings a reward gives on the day it finishes, tried in a fork; kept for a year"""
        L=[i for i in L if i not in F.dryc or F.W.day-F.dryc[i][0]>=365]
        if not L:return
        r,w=os.pipe();sys.stdout.flush();pid=os.fork()
        if pid==0:
            os.close(r);o={}
            for i in L:
                a,b=os.pipe();p2=os.fork()
                if p2==0:
                    try:
                        n=F.net();mv=lambda:sum(z*F.W.mod(F.me,k) for k,z in VAL.items())+6*(not any(i in F.me.ex['ideas'] for i in LOCKS));q0=mv();c=F.count();st=F.W.stab(F.me);pp=F.me.ex['pp'];F.events=False;F.finish(i);d=F.count();d.subtract(c);x=[F.net()-n,sum(PRICE.get(k,0)*z for k,z in d.items()),d['industrial_complex'],F.W.stab(F.me)-st,F.me.ex['pp']-pp,mv()-q0]
                    except BaseException:x=None
                    try:os.write(b,json.dumps(x).encode())
                    finally:os._exit(0)
                os.close(b);s=os.read(a,4096);os.close(a);os.waitpid(p2,0);o[i]=json.loads(s) if s else None
            try:
                f=os.fdopen(w,'w');json.dump(o,f);f.close()
            finally:os._exit(0)
        os.close(w)
        with os.fdopen(r) as f:o=json.load(f)
        os.waitpid(pid,0)
        for i,x in o.items():F.dryc[i]=(F.W.day,*(x or (0.0,0.0,0,0.0,0.0,0.0)))
    def choose(F):
        if F.policy=='list':
            F.PL=F.PL if getattr(F,'PL',None) is not None else []
            for i in F.glist:
                if i in F.X and i not in F.done and F.free(i) and F.pre(i) and F.avail(i):F.used=getattr(F,'used',0)+1;return i
            F.policy='ai'
            try:return super().choose()
            finally:F.policy='list'
        gd=F.policy=='guide'
        if gd:F.policy='wise'
        try:return F.choose2(gd)
        finally:
            if gd:F.policy='guide'
    def polit(F,i):
        if not hasattr(F,'pol'):F.pol={}
        if i not in F.pol:F.pol[i]=bool(words(F.X[i]['rw'] if isinstance(F.X[i]['rw'],list) else [])&POLIT)
        return F.pol[i]
    def choose2(F,gd):
        if F.policy not in('careful','wise','wise2'):return super().choose()
        g=F.me.v['gdp_total'];T=max(0.0,F.me.v.get('treasury',0));civ=F.W.lvl(F.me,'industrial_complex');memo={};P={}
        for i in F.X:
            if F.free(i):
                p=F.path(i,memo,())
                if p and len(p)<=3 and all(F.avail(k) for k in p) and not(gd and any(F.polit(k) for k in p)):P[i]=p
        F.dry(sorted({k for p in P.values() for k in p}))
        def ok(i):
            _,m,b,c,ds,dp,mv=F.dryc[i]
            if F.policy in('wise','wise2') and (ds<-.021 or dp<-30):return False   # nobody takes a focus that makes the people angry just for a little money
            return m>=-max(.02*g,.5*T) or (civ<1 and c>0 and m>=-2.5*g)
        best=(.5,None)
        for i,p in P.items():
            if not all(ok(k) for k in p):continue
            v=sum(F.dryc[k][1]+F.dryc[k][2] for k in p)/g*100
            if F.policy in('wise','wise2'):v+=sum(F.dryc[k][4]*30+F.dryc[k][5]*.01 for k in p)   # 5 % stability = 1.5 % of GDP, 100 political power = 1 %
            if F.policy=='wise2':v+=F.YV*sum(F.dryc[k][6] for k in p)
            s=v/sum(F.X[k]['cost'] for k in p)*10
            if s>best[0]:
                r=[k for k in p if F.pre(k)]
                if r:best=(s,min(r,key=lambda k:F.X[k]['cost']))
        F.picked=getattr(F,'picked',[])
        if best[1]:F.picked.append((best[1],round(best[0],2)));return best[1]
        R=[(i,max(0.0,F.weigh2(i))) for i in P if len(P[i])==1 and ok(i) and F.dryc[i][1]+F.dryc[i][2]>=-.002*g];s=sum(w for _,w in R)
        if not R:return None
        if s<=0:return R[0][0]
        x=F.rng.random()*s
        for i,w in R:
            x-=w
            if x<=0:return i
        return R[-1][0]
WSEED=False   # True: the seed also changes the luck of the world (foreign investors, projects); before, only the luck of events and focuses
def play(tag,years,policy,mod=SP+'build/F/MD_Auto_Economy',seed=1,events=True,extra=True,stop=False,root='md203'):
    import run10,world;sys.modules['__main__'].Data=world.Data
    W=run10.World(run10.SP+root,tag,seed=seed if WSEED else 1);W.AUTOIMPORT=False;W.HANDOIL=False;run10.loadmod(W,mod);m=W.main;W.unk.clear();W.unkT.clear();v=m.v;lm=[W.G.v['month']]
    def h(W):
        if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
        W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
    F=FX(W,policy,h,events=events,extra=extra,seed=seed);F.glist=GUIDE.get(F.tree['id'],[]);W.run('MDAE_enable',m);zero=None;pc=lambda:round(100*v.get('debt',0)/v['gdp_total'],1);d=[pc()];g=[round(v['gdp_total'],2)];cuts=[];last=0
    for n in range(1,int(years*52.143)+1):
        W.step_week(h);c=W.bkn['collapse']
        if c>last:cuts.append(2000+int(n/52.143));last=c
        if n%52==0:d.append(pc());g.append(round(v['gdp_total'],2))
        if v.get('debt',0)/v['gdp_total']>=.005:zero=None
        elif zero is None:zero=round(2000+n/52.143,1)
        if stop and zero and n>=521:break
    return dict(tag=tag,policy=policy,seed=seed,events=events,bk=dict(W.bkn or {}),prot=dict(W.prot or {}),tree=F.tree['id'],zero=zero,debt=d,gdp=g,cuts=cuts,nf=sum(not i.startswith('(') for _,i in F.log),log=F.log,idle=F.idle,nev=sum(F.nev.values()),ev=F.nev.most_common(20),evmoney=round(F.evmoney,1),ran=dict(F.ran),lost=dict(F.lost),unk=W.unk.most_common(14),unkT=W.unkT.most_common(14),bad=F.bad.most_common(9))
def one(a):
    tag,pol,seed,Y,stop,ev=a
    try:t=time.time();r=play(tag,Y,pol,seed=seed,events=ev,stop=stop);r['time']=round(time.time()-t,1);return r
    except Exception:
        import traceback;return dict(tag=tag,policy=pol,seed=seed,err=traceback.format_exc()[-500:])
if __name__=='__main__':
    # OUT POLICIES SEEDS PROCS YEARS STOP(1/0) EVENTS(1/0) TAGS|FILE
    from multiprocessing import Pool
    out,pol,seeds,n,Y,stop,ev,T=sys.argv[1:9];t=time.time();onact(SP+'md203');focussim.evindex(SP+'md203')
    T=open(SP+T).read().strip().split(',') if T.endswith('.txt') else T.split(',')
    J=[(x,p,int(s),float(Y),stop=='1',ev=='1') for x in T for p in pol.split(',') for s in seeds.split(',')]
    with Pool(int(n),maxtasksperchild=3) as p,open(SP+out,'w') as f:
        for r in p.imap_unordered(one,J,1):f.write(json.dumps(r,default=str)+'\n');f.flush()
    print('time',round(time.time()-t))
