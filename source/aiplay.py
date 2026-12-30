"""aiplay.py OUT YEARS PROCS ROOT TAGS SEED   a country played like the game's AI plays it: Millennium Dawn's own AI scripts for money, its idea weights
for laws, its construction strategies, its focuses and events. For the comparison with the developers' unattended runs."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,re,glob,os,collections,pickle,math;sys.path.insert(0,HERE)
from multiprocessing import Pool
import world,run10,focusx,aidec
from pdx import parse
from world import Fr,isnum
PRIO=['fossil_powerplant','renewable_energy_infra','nuclear_reactor','enrichment_facility','industrial_complex','internet_station','microchip_plant','arms_factory','dockyard','fuel_silo','composite_plant','offices']
CATS=('trade_laws','employment_pressure','healthcare_privatization','mining_policies','critical_infrastructure','reserve_currency','currency_backing','corruption','bureaucracy','crime_fighting','education_budget','health_budget','social_budget','economic_cycles')
def load(root):
    p=world.SP+'aidata_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the line below
    I=collections.defaultdict(list);S={}
    def rd(f):
        try:return parse(open(f,encoding='utf-8-sig',errors='replace').read())
        except Exception as e:print('skip',f,str(e)[:60]);return []
    for f in sorted(glob.glob(root+'/common/ideas/*.txt')):
        T=rd(f);C={k[1:]:float(z) for k,_,z in T if k.startswith('@') and isinstance(z,str) and isnum(z)}
        for k,_,b in T:
            if k!='ideas':continue
            for c,_,x in b:
                if c not in CATS:continue
                for n,_,y in x:
                    if isinstance(y,list):
                        d={a:z for a,_,z in y};I[c].append((n,float(d.get('cost',150)) if isnum(str(d.get('cost',150))) else 150.,d.get('available',[]),d.get('allowed',[]),d.get('ai_will_do',[]),C))
    for f in sorted(glob.glob(root+'/common/ai_strategy/*.txt')):
        for n,_,x in rd(f):
            if not isinstance(x,list):continue
            d={a:z for a,_,z in x};st=[{a:z for a,_,z in y} for k,_,y in x if k=='ai_strategy']
            st=[(s['type'],s['id'],float(s['value'])) for s in st if s.get('type') in('building_target','build_building') and isnum(str(s.get('value')))]
            if st:S[f'{os.path.basename(f)}:{n}']=(d.get('allowed',[]),d.get('enable',[]),st)
    r=(dict(I),S);pickle.dump(r,open(p,'wb'));return r
# Regular difficulty, AI countries only: diff_normal_ai in common/modifiers/00_static_modifiers.txt (same in 2.0.3 and in the newer version)
BONUS=dict(foreign_influence_modifier=.05,foreign_influence_defense_modifier=.05,interest_rate_multiplier_modifier=-1,tax_gain_multiplier_modifier=.15,tax_rate_change_multiplier_modifier=-.15,research_speed_factor=.05,
 **{k+'_cost_multiplier_modifier':-.15 for k in('personnel','bureaucracy','police','education','health','social')})
def bonus(W):
    if not W.R.get('aibonus',True):return
    x=W.main.ex.setdefault('extra',{})
    for k,z in BONUS.items():x[k]=x.get(k,0.0)+z
    W.mdirty=True
class AI:
    def __init__(A,W,o=None):
        A.W=W;A.me=W.main;A.o=dict(prop=1.0,**(o or {}));A.I,A.S=load(W.root);A.me.ex['ai']=True;bonus(W);A.log=collections.Counter();A.bad=collections.Counter()
        T=lambda b:W.trig(b,W.consts);fr=Fr(A.me)
        A.L={c:[(n,p,T([z for z in av if z[0]!='X']),A.score(w,C)) for n,p,av,al,w,C in L if A.ok(T(al),fr)] for c,L in A.I.items()}
        A.ST=[(k,T(en),st) for k,(al,en,st) in A.S.items() if A.ok(T(al),fr)]
        A.mon=W.G.v['month'];A.rng=__import__('random').Random(5)
        A.dec=aidec.Dec(A) if A.o.get('dec',1) else None
        world.manycountries(W);A.t0=W.day;p=world.SP+'mig_'+os.path.basename(W.root)+'.json';A.mig=json.load(open(p)) if os.path.exists(p) else None
        A.glob()
        A.scripts=[n for n in('ai_lower_expected_spending_on_deficit','recalculate_law_desires','ai_buy_economic_cycle_upgrade','calculate_ai_taxes_desire') if n in W.E]
    def ok(A,t,fr):
        try:return bool(t(fr))
        except Exception as e:A.bad[str(e)[:60]]+=1;return False
    def score(A,w,C):
        W=A.W;P=[]
        for k,_,z in w:
            if k in('base','factor') and isinstance(z,str):P.append(('base',W.val(z,{**W.consts,**C}),None))
            elif k=='modifier':
                c=[y for y in z if y[0] not in('add','factor')];t=W.trig(c,{**W.consts,**C})
                for a,_,y in z:
                    if a in('add','factor'):P.append((a,W.val(y,{**W.consts,**C}),t))
        def f(fr):
            s=1.0
            for a,x,t in P:
                if t is not None and not A.ok(t,fr):continue
                if a=='base':s=x(fr)
                elif a=='add':s+=x(fr)
                else:s*=x(fr)
            return s
        return f
    def run(A,n):
        W=A.W;W.tmp.clear();W.reason='ai'
        try:W.run(n,A.me)
        except Exception as e:A.bad[f'{n}: {type(e).__name__} {str(e)[:60]}']+=1
    def glob(A):
        """averages over all countries that one country cannot compute alone (measured with migprobe.py; world GDP grows 7 % a year in the developers' runs)"""
        G=A.W.G.v
        if A.mig:G['world_immigration_fill']=A.mig['fill'];G['world_emigration_share']=A.mig['share']
        G['world_trade_factor']=1.07**((A.W.day-A.t0)/365);G['world_gdp_start']=85267.0;G['world_gdp']=85267.0*G['world_trade_factor']
    def week(A,W):
        me=A.me;v=me.v;fr=Fr(me);A.glob()
        if W.R['invest']:
            if 'update_population_growth_floor' in W.E:A.run('update_population_growth_floor')
            if 'buy_fuel_from_the_market_effect' in W.E and me.ex['fuel']<.2*W.fuelcap(me):   # MD_on_actions.txt, "AI had no fuel purchase"
                n=max(1,min(20,round((v['gdp_per_capita']*.02+.1)*v['population_total_m']*19*504/100000)))
                for _ in range(n):A.run('buy_fuel_from_the_market_effect')
                A.log['fuel from the market']+=n
        if W.G.v['month']!=A.mon:
            A.mon=W.G.v['month']
            for n in A.scripts:A.run(n)
            if 'policy_transition_monthly_decay' in W.E and 'policy_transition_costs' in me.ex['dyn']:A.run('policy_transition_monthly_decay')
            if 'space_auto_ai_monthly' in W.E:A.run('space_auto_ai_monthly')
        if 'ai_repay_debt' in W.E:A.run('ai_repay_debt')
        A.invest();A.oil();A.laws(fr);A.slots();A.build(fr)
        if A.dec:A.dec.week()
    def invest(A):
        """investments_event.10 (the AI takes nearly every offer unless it pays 10 % interest) and .500 (regional powers invest abroad while interest is under 5 %)"""
        W=A.W;me=A.me;v=me.v
        if v.get('interest_rate',0)<9.999:me.flags['int_auto_accept_investment_flag']=(1.0,1e9)
        else:me.flags.pop('int_auto_accept_investment_flag',None)
        if not {'regional_power','large_power','great_power','super_power'}&set(me.ex['ideas']):return
        if v.get('interest_rate',0)<5 and v['treasury']>12 and v.get('debt_ratio',0)<2.5 and not A.ok(W.trig([('ai_has_high_deficit','=','yes')],W.consts),Fr(me)) and A.rng.random()<A.o.get('out',7)/52:
            p=7.5*max(.2,1+W.mod(me,'investment_cost_modifier'));v['treasury']-=p;v['int_investments']=v.get('int_investments',0)+p;A.log['invests abroad']+=1
    want=0.0
    def oil(A):
        """the engine's AI buys oil for its fuel, with at most 45 % of its factories (MAX_FACTORY_TO_TRADE_FOR_FUEL_IN_PEACE)"""
        W=A.W;me=A.me;I=me.ex.setdefault('imp',{});W.HANDOIL=True;w=W.OILWANT(me);W.HANDOIL=False
        dry='no_fuel_penalties_modifier' in me.ex['ideas'] or me.ex.get('fuel',0)<=0
        A.want=max(w,A.want) if dry else w              # power plants that stand still use no fuel: remember what they need
        cap=W.fuelcap(me);x=A.want*(1.25 if me.ex.get('fuel',0)<.25*cap else 1.0)
        need=max(0.0,x+W.consumed(me,'oil')-(W.produced(me,'oil')-W.exported(me,'oil')))
        n=min(math.ceil(need/8-1e-6),math.floor(.45*(W.lvl(me,'industrial_complex')+W.gotciv(me))))
        if I.get('oil',0)!=8*n:I['oil']=8*n;W.mdirty=True
    def slots(A):
        W=A.W;v=A.me.v;fr=Fr(A.me)
        for tr,d,fl in(('can_gain_gdp_research_slot','gdp_gain_slot','gdp_gain_industry_slot_flag'),('can_gain_gdp_c_research_slot','gdp_c_gain_slot','gdp_gain_developmental_size_flag')):
            if tr in W.T and not W.flag(A.me,fl):
                try:
                    W.tmp.clear()
                    if W.trig([(tr,'=','yes')],W.consts)(fr):W.eff([('activate_decision','=',d)],W.consts)(fr);A.me.flags[fl]=(1.0,W.day+240);A.log[d]+=1
                except Exception as e:A.bad['slot '+str(e)[:50]]+=1
    def laws(A,fr):
        W=A.W;me=A.me;best=None
        for c,L in A.L.items():
            cur=[x for x in L if x[0] in me.ex['ideas']];cs=cur[0][3](fr) if cur else 0.0
            for n,p,av,sc in L:
                if n in me.ex['ideas']:continue
                W.tmp.clear();s=sc(fr)
                if s>max(0,cs) and A.ok(av,fr):
                    p=p*max(0,1+W.mod(me,c+'_cost_factor'))
                    if best is None or s>best[0]:best=(s,n,p,c)
        if best and me.ex['pp']>=best[2]:
            me.ex['pp']-=best[2];W.tmp.clear();W.eff([('add_ideas','=',best[1])],W.consts)(fr);A.log[best[1]]+=1;A.run('ingame_update_setup')
    def build(A,fr):
        W=A.W;me=A.me;civs=W.availciv(me);want=max(1,int(math.ceil(civs/15))+1)
        if len(W.queue)>=want or civs<=0:return
        tg={};wt=collections.Counter()
        for k,en,st in A.ST:
            W.tmp.clear()
            if A.ok(en,fr):
                for t,b,x in st:
                    if t=='building_target':tg[b]=max(tg.get(b,0),x)
                    else:wt[b]+=x
        n=0
        while len(W.queue)<want and n<8:
            n+=1;have=lambda b:sum(x.ex['b'].get(b,0) for x in me.ex['states'])+sum(1 for q in W.queue if q[1]==b);done=False   # off-map factories do not count for the plan
            for b in sorted(tg,key=lambda b:PRIO.index(b) if b in PRIO else 99):
                if have(b)<tg[b] and b in W.D.bld and not(b in wt and wt[b]<=-20) and A.place(b):done=True;break
            if done:continue
            # the plan is done: the engine chooses by its own building priorities (civilian .90, military .65, infrastructure .25), changed by the build_building strategies
            C=dict(industrial_complex=.90 if v_un(me)>.01 else .2,arms_factory=.65*A.o.get('mil',1.0) if W.lvl(me,'industrial_complex')>=5 else 0,infrastructure=.25)
            for b,x in wt.items():
                if b in C:C[b]=max(0.0,C[b]*(1+x/20))
                elif x>0 and b in W.D.bld:C[b]=.05*x
            done=False
            while C and not done:
                r=A.rng.random()*sum(C.values())
                if sum(C.values())<=0:break
                for b,x in C.items():
                    r-=x
                    if r<=0:break
                done=A.place(b);C.pop(b)
            if not done:break
    def place(A,b):
        W=A.W;best=None;bs=-1
        for s in A.me.ex['states']:
            if W.free(s,b,True)<=0:continue
            x=1+s.ex['b'].get('infrastructure',0)*.125+.01*A.rng.random()-(.3*s.ex['b'].get(b,0) if b in('infrastructure','internet_station','rail_terminal') else 0)
            if W.R.get('aiprice'):x=x*W.D.bld[b]['cost']/max(1,W.cost(s,b))
            if best is None or x>bs:bs=x;best=s
        if best is None:return False
        best.ex['q'].append(b);W.queue.append([best,b,0.0]);W.ordered[b]+=1;return True
def v_un(me):return me.v.get('total_unemployed_percentage_display',0)
def snap(W):
    m=W.main;v=m.v;L=lambda b:W.lvl(m,b)
    return dict(gdp=v['gdp_total'],debt=v.get('debt',0),tre=v['treasury'],rate=v['treasury_rate'],int=v['interest_rate'],ct=v['corporate_tax_rate'],pt=v['population_tax_rate'],stab=W.stab(m),pp=m.ex['pp'],civ=L('industrial_complex'),civt=L('industrial_complex')+math.floor(W.gotciv(m)),mil=L('arms_factory'),dock=L('dockyard'),off=L('offices'),agr=L('agriculture_district'),chip=L('microchip_plant'),comp=L('composite_plant'),fos=L('fossil_powerplant'),net=L('internet_station'),inf=L('infrastructure'),prod=v['overall_productivity'],un=v_un(m),pc=v['gdp_per_capita'],infl=v.get('inflation_rate_var',0),fuel=v.get('fuel_k',0),avail=W.availciv(m),spd=1+W.mod(m,'production_speed_buildings_factor'),grow=W.mod(m,'productivity_growth_modifier'),cyc=[i for i in m.ex['ideas'] if i in('depression','recession','stagnation','stable_growth','fast_growth','economic_boom')])
def play(a):
    tag,Y,root,seed,o=a
    sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R.update((o or {}).get('R',{}))
    try:
        W=run10.World(run10.SP+root,tag,seed=seed);A=AI(W);W.main.v.setdefault('treasury',0.0);F=focusx.FX(W,'ai',A.week,events=True,seed=seed);r=[(2000.0,snap(W))]
        for n in range(1,int(Y*52.143)+1):
            W.step_week(A.week)
            if n%13==0:r.append((round(2000+n/52.143,2),snap(W)))
        return tag,seed,r,dict(log=A.log,bad=A.bad.most_common(8),built=dict(W.built),dec=A.dec.used.most_common(25) if A.dec else [],decbad=A.dec.bad.most_common(5) if A.dec else [],nd=len(A.dec.L) if A.dec else 0,warn=W.warn.most_common(6),focus=len(F.log)),None
    except Exception:
        import traceback;return tag,seed,None,None,traceback.format_exc()[-700:]
if __name__=='__main__':
    out,Y,n,root,T,seeds=sys.argv[1:7]
    OV=json.loads(sys.argv[7]) if len(sys.argv)>7 else None;J=[(t,float(Y),root,int(s),OV) for t in T.split(',') for s in seeds.split(',')];load(world.SP+root);aidec.load(world.SP+root);focusx.onact(world.SP+root);__import__('focussim').evindex(world.SP+root)
    focusx.onact(world.SP+root);focusx.focussim.evindex(world.SP+root);focusx.focussim.focusdata.load(world.SP+root)
    with Pool(int(n),maxtasksperchild=2) as p:R=list(p.imap_unordered(play,J))
    json.dump(R,open(out,'w'))
    for t,s,r,i,e in R:
        if e:print(t,'ERROR',e);continue
        print(t,i)
        for y,x in r[::4]:print('  ',y,{k:(round(z,2) if abs(z)<10 else round(z)) if not isinstance(z,list) else z for k,z in x.items()})
