import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import random
import json
# Loads real Millennium Dawn countries and runs MD's own weekly/monthly economy scripts on them.
import sys,os,glob,re,collections,pickle,math
sys.path.insert(0,HERE)
from pdx import *
SP=HERE
TECHSKIP=set('research_cost start_year ai_will_do folder path allow allowed categories enable_equipments enable_equipment_modules enable_subunits enable_building doctrine xp_research_type xp_boost_cost xp_research_bonus xp_unlock_cost show_equipment_icon show_effect_as_desc force_use_small_tech_layout dependencies xor sub_technologies sub_tech_index on_research_complete on_research_complete_limit is_special_project_tech enable_tactic allow_branch desc special_project_specialization xp_research_type name'.split())
def dct(v,k):
    return v if isinstance(v,str) else {a:z for a,_,z in v}.get(k)
class Data:
    """static game data, cached"""
    def __init__(D,root):
        D.root=root;D.ideas={};D.cat={};D.techs={};D.dyn={};D.bld={};D.onadd={};D.onrem={};D.idea_c={};D.states={};D.defcat={}
        rd=lambda p:[(f,parse(open(f,encoding='utf-8-sig',errors='replace').read())) for f in sorted(glob.glob(root+p))]
        def consts(t):return {k:v for k,_,v in t if k and k[0]=='@'}
        for f,t in rd('/common/ideas/*.txt'):
            c=consts(t)
            for k,_,b in t:
                if k!='ideas' or not isinstance(b,list):continue
                for cat,_,xs in b:
                    if not isinstance(xs,list):continue
                    law=any(a=='law' and z=='yes' for a,_,z in xs)
                    for idn,_,x in xs:
                        if not isinstance(x,list):continue
                        md={}
                        for a,_,z in x:
                            if a=='modifier':
                                for m,_,q in z:
                                    if m=='hidden_modifier' and isinstance(q,list):
                                        for m2,_,q2 in q:
                                            if isinstance(q2,str):md[m2]=c.get(q2,q2)
                                    elif isinstance(q,str) and m!='custom_modifier_tooltip':md[m]=c.get(q,q)
                            if a=='on_add':D.onadd[idn]=(z,c)
                            if a=='on_remove':D.onrem[idn]=(z,c)
                        D.ideas[idn]={m:float(q) for m,q in md.items() if isnum(q)}
                        D.cat[idn]=(cat,law)
                        if any(a=='default' and z=='yes' for a,_,z in x) and law:D.defcat[cat]=idn
        for f,t in rd('/common/technologies/*.txt'):
            c=consts(t)
            for k,_,b in t:
                if k!='technologies':continue
                for n,_,x in b:
                    if not isinstance(x,list):continue
                    md={};yr=2100;en={}
                    for a,_,z in x:
                        if isinstance(z,str) and isnum(c.get(z,z)) and a not in TECHSKIP:md[a]=md.get(a,0)+float(c.get(z,z))
                        if a=='start_year':yr=int(float(c.get(z,z)))
                        if a=='enable_building':
                            d={p:q for p,_,q in z};en[d['building']]=max(en.get(d['building'],0),int(float(d['level'])))
                    paths=[ [q for p,_,q in z if p=='leads_to_tech'][0] for a,_,z in x if a=='path' and any(p=='leads_to_tech' for p,_,q in z)]
                    cost=[c.get(z,z) for a,_,z in x if a=='research_cost']
                    D.techs[n]=dict(mod=md,year=yr,en=en,file=os.path.basename(f),paths=paths,cost=float(cost[0]) if cost and isnum(cost[0]) else 1.0,allow=[(z,c) for a,_,z in x if a in('allow','allow_branch')],deps=[z for a,_,z in x if a=='dependencies'])
        for f,t in rd('/common/dynamic_modifiers/*.txt'):
            c=consts(t)
            for n,_,x in t:
                if isinstance(x,list):D.dyn[n]=([(a,c.get(z,z)) for a,_,z in x if isinstance(z,str) and a not in('icon','custom_modifier_tooltip','attacker_modifier')],c)
        for f,t in rd('/common/buildings/*.txt'):
            for k,_,b in t:
                if k!='buildings':continue
                for n,_,x in b:
                    d={a:z for a,_,z in x};lc={a:z for a,_,z in d.get('level_cap',[])}
                    D.bld[n]=dict(cost=float(d.get('base_cost',0)),extra=float(d.get('per_level_extra_cost',0)),shared=lc.get('shares_slots')=='yes',max=int(lc.get('state_max',50)),st={a:float(z) for a,_,z in d.get('state_modifiers',[]) if isinstance(z,str) and isnum(z)},ct={a:float(z) for _,_,q in d.get('country_modifiers',[]) if isinstance(q,list) for a,_,z in q if isinstance(z,str) and isnum(z)})
        D.static={}
        for f,t in rd('/common/modifiers/*.txt'):
            for n,_,x in t:
                if isinstance(x,list):D.static[n]={a:float(z) for a,_,z in x if isinstance(z,str) and isnum(z)}
        D.scat={}
        for f,t in rd('/common/state_category/*.txt'):
            for k,_,b in t:
                for n,_,x in b:
                    if isinstance(x,list):
                        for a,_,z in x:
                            if a=='local_building_slots':D.scat[n]=int(z)
        for f,t in rd('/history/states/*.txt'):
            for k,_,b in t:
                if k=='state':
                    d={a:z for a,_,z in b};D.states[int(d['id'])]=(d,os.path.basename(f))
        D.countries={os.path.basename(f)[:3]:f for f in glob.glob(root+'/history/countries/*.txt')}
def data(root):
    p=SP+'cache_'+os.path.basename(root)+'.pkl'
    # safe: this cache file is written only by the line below, in my own scratch folder
    if os.path.exists(p):return pickle.load(open(p,'rb'))
    sys.setrecursionlimit(10000);D=Data(root);pickle.dump(D,open(p,'wb'));return D
SHARED=('industrial_complex','arms_factory','dockyard','offices','agriculture_district','microchip_plant','composite_plant','synthetic_refinery','stronghold_network','naval_headquarters','energy_infrastructure','industrial_infrastructure')
DEFLAWS=1
# the rules of the game engine the simulator copies. RULE = as confirmed in the study, OLD = what the simulator used until version 1.0 of the mod
RULE=dict(base=4.0,      # construction points per factory and day (MD: BASE_FACTORY_SPEED = POWERED_FACTORY_SPEED = 4)
    cgmult=True,         # factors on consumer goods are multiplied with each other, not added
    exportciv=True,      # the factories that buyers pay are used by the exporter
    infraflag=True,      # infrastructure speeds up only the buildings that have infrastructure_construction_effect
    army=True,           # army, fleet, air force and stockpile of the start cost money
    slots=True,          # technologies need research slots and time. False = every economy technology is known one year after its date
    facdec=True,         # decisions of the internal factions work, and their opinion fades 0.5 a month (default game rule)
    historical=True,     # AI follows its historical focuses, as in the developers' runs and the game's default
    infl=True,subj=True,           # every country with influence in the player's country takes part (False: only the big powers, as before 1 January 2027)
    invdyn=True,         # foreign offers follow the country's situation (invdyn.json) instead of a fixed list of 2000
    migrate=True,        # there are other countries, so people move between them (global.countries^num)
    civtrade=True,       # num_of_civilian_factories counts the factories gained by trade
    lawexport=True,      # resource_exported = all the trade law offers (it earns money); only the part that is sold brings factories
    market=True,         # world prices = start price x 2 x demand / supply, from the second month on (recalculate_resources_price)
    popfloor=-9.0,       # lowest value of 1 + monthly_population
    invest=True,         # offers of foreign investors (invrate.json: how many a year each country gets). Whoever accepts pays 10 % and keeps the building
    fdi2=True,           # every foreign investor and every country he could choose is modelled (fdimodel.py); False = a fixed number of offers a year
    idlefuel=True,       # vehicles of units that stand still burn 5 % of their fuel use (ARMY_IDLE_FUEL_MULT)
    un=True,             # the United Nations: members of an aid program pay 1-2.5 % of their income for it, countries that receive aid get factories, speed, research and productivity
    wstart=672.8,wprod=2.2,wgdp=.06,   # the world: average productivity after the first month (worldsnap2.py), what it gains a month and how much the world's GDP grows a year (worldgrow.py)
    ratio=1.0,           # demand of the world for resources, times the values measured on the first day
    renew=.5,            # luck of wind and sun, MD draws it for each state every month
    offers=1.0,          # number of foreign offers, times invrate.json
    stab=0.0,pp=0.0,     # extra stability and political power a day (only to test how much they matter)
    revloss=True,        # a revolt breaks something every month with 30 % (protests.104-106) and costs 30 productivity in every state it spreads to
    calm=.05,            # rebel states: compliance a day at 0 % compliance (Millennium Dawn's COMPLIANCE_GROWTH_BASE is .1, the engine's decay is not published). None = until version 1.0: only the protest strength counted
    clock=True)          # everything Millennium Dawn runs on the first day, every month and every January for a country (research slots by size, bonuses of the ruling party, cartels, literacy, size of the states ...)
OLD=dict(invdyn=False,migrate=False,facdec=False,civtrade=False,base=8.0,cgmult=False,exportciv=False,infraflag=False,army=False,slots=False,lawexport=False,market=False,popfloor=.2,clock=False,un=False,invest=False,idlefuel=False,wstart=None,wprod=1.0,wgdp=.04,ratio=1.0,renew=.5,offers=1.0,stab=0.0,pp=0.0)
GR={}
def gamerule(root,v):
    """is this option the default setting of its game rule (common/game_rules)?"""
    if root not in GR:
        D={}
        for f in glob.glob(root+'/common/game_rules/*.txt'):
            for k,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
                if isinstance(b,list):
                    z=next((z for a,_,z in b if a=='default'),None)
                    if z:D[k]=next((y for x,_,y in z if x=='name'),None)
        GR[root]=D
    d={a:z for a,_,z in v} if isinstance(v,list) else {}
    return d.get('option') is not None and GR[root].get(d.get('rule'))==d.get('option')
class World(Lang):
    R=RULE
    def __init__(W,root,tag,year=2000,seed=1,verbose=False):
        W.D=data(root);D=W.D
        super().__init__(root);W.rng.seed(seed);W.year=year;W.date0=year;W.countries=[];W.opm={};W.from_scope=None;W.root_scope=None
        W.warn=collections.Counter()
        W.G.v.update({'year':float(year),'month':1.0,'threat':0.0,'average_world_productivity':650.0,'productivity_center':1000.0,'roi_rate_cap':0.2,'date':0.0,'difficulty':float(os.environ.get('MDDIFF','2'))})
        W.engine();W.BCT=[b for b,x in D.bld.items() if x['ct']]
        me=W.mkcountry(tag,1000);W.main=me;W.tags[tag]=me;me.ex['ai']=False
        sts=[]
        for i,(d,f) in D.states.items():
            h=d.get('history',[])
            own=[z for a,_,z in h if a=='owner']
            if own and own[0]==tag:sts.append(W.mkstate(i,d,f,me))
        if not sts:raise Exception('no states for '+tag)
        me.ex['states']=sts
        W.others();W.sellers()
        if W.R.get('fdi2'):W.investors();W.influencers();W.subject()
        W.root_scope=me
        W.mdirty=True
        W.history(tag)
        W.startup()
        W.opm.clear()
        if W.R.get('fdi2'):
            import fdimodel
            W.fdi=[];W.fdin=collections.Counter();W.infgain={};W.fdx=fdimodel.FDI(W,W.R.get('fdiopt'))
    # ---- scopes
    TAGNR={}
    def mkcountry(W,tag,id):
        # the game numbers countries in the order of common/country_tags, and some scripts compare these numbers (bailouts from influential countries)
        O=World.TAGNR.get(W.root)
        if O is None:O=World.TAGNR[W.root]={t:i for i,t in enumerate(re.findall(r'^\s*([A-Z][A-Z0-9]{2})\s*=\s*"',''.join(open(f,encoding='utf-8-sig',errors='replace').read()+'\n' for f in sorted(glob.glob(W.root+'/common/country_tags/*.txt'))),re.M))}
        if W.main is not None and tag in O and W.main.tag in O:id=1000+O[tag]-O[W.main.tag]
        c=Scope('c',id,tag);c.ex.update(states=[],ideas=set(),techs=set(),dyn={},missions=set(),off=collections.Counter(),gov='democratic',stab=0.65,popu={},ws=0.5,pp=0.0,ai=True,owner=None,bcost={},focus=set(),slots=2,timed={},cache={},fuel=1e9,neighbors=[],decisions=set())
        c.ex['owner']=c;c.ex['origtag']=tag;W.ids[id]=c;W.countries.append(c);W.tags[tag]=c;return c
    def mkstate(W,i,d,f,owner):
        s=Scope('s',-i,f[:-4]);b=collections.Counter();v={};mods=[]
        cat=d.get('state_category','state_00').strip('"')
        for a,_,z in d.get('history',[]):
            if a=='buildings':
                for n,_,q in z:
                    if n and not n.isdigit() and isinstance(q,str) and isnum(q):b[n]+=int(float(q))
                    elif isinstance(q,list):
                        for n2,_,q2 in q:
                            if n2 in('naval_base','bunker','coastal_bunker') :b[n2]+=int(float(q2))
            elif a=='set_variable':
                n,_,q=z[0]
                if isnum(q):v[n]=float(q)
            elif a=='add_state_modifier' or a=='add_dynamic_modifier':mods.append(z)
        s.ex.update(b=b,owner=owner,cat=cat,res={a:float(z) for a,_,z in d.get('resources',[]) if isnum(z)},pop=float(d.get('manpower',0)),q=[],extra=0,dyn={},cores={owner.tag})
        s.v.update(v);W.ids[-i]=s
        for z in mods:
            m=[q for a,_,q in z if a=='modifier']
            if m and isinstance(m[0],str):s.ex['dyn'][m[0]]=None
        return s
    def others(W):
        """big resource owners the player can buy from"""
        for k,t in enumerate(W.EXPORTERS):
            if t==W.main.tag or t not in W.D.countries:continue
            c=W.mkcountry(t,2001+k);c.ex['bmax']={}
            for i,(d,f) in W.D.states.items():
                own=[z for a,_,z in d.get('history',[]) if a=='owner']
                if own and own[0]==t and d.get('resources'):c.ex['states'].append(W.mkstate(i,d,f,c))
            c.ex['ideas'].add('mixed_economy');c.ex['imp']={}
    EXPORTERS=('SAU','SOV','VEN','CHI','USA','CAN','SAF','KAZ','TUR','THA','IND')
    # reactor fuel: enrichment plants, made per week, used per week, stock at the start. Other buyers take half of what is left over
    ENRICH={'USA':(2,700,1066,82500),'SOV':(4,1400,246,15000),'FRA':(2,700,738,45000),'GER':(1,350,264,20000),'ENG':(1,350,164,300),'HOL':(1,350,33,2500),'CHI':(2,700,70,300),'JAP':(2,700,462,300),'RAJ':(1,350,35,2500)};SELLSHARE=0.5
    ENEMY=0.0  # strength of all enemies compared with the own country
    fdx=None
    CHRIST=None
    def collection(W,name,f):
        """sums over other countries: the Vatican gets a share of the GDP of all Christian countries (gdpday1.json = every country's GDP on day one, as in christday1.json)"""
        if name=='christian_countries_of_the_world_collection':
            if World.CHRIST is None:World.CHRIST=json.load(open(SP+'christday1.json'))
            c=W.__dict__.get('_christ')
            if c is None:c=W._christ=Scope('c',-77,'XXX');c.ex.update(states=[],ideas=set(),techs=set(),dyn={},missions=set())
            c.v['gdp_total']=sum(v for t,v in World.CHRIST.items() if t!=W.main.tag)*(1+W.R['wgdp'])**(W.day/365);return (c,)
        return Lang.collection(W,name,f)
    def investors(W):
        """the powers that invest abroad, with what the scripts can ask about them (statesnap.py)"""
        import fdimodel
        if fdimodel.FDI.ST is None:
            class X:pass
            x=X();x.main=W.main;x.rng=random.Random(1);x.day=0;x.tags={};x.ids={}
            try:fdimodel.FDI(x)
            except Exception:pass
        F=fdimodel.FDI;A=W.G.arr.setdefault('PR_regional_or_greater_powers',[])
        for k,t in enumerate(sorted(F.PW)):
            if t==W.main.tag or t not in F.ST:continue
            c=W.tags.get(t) or W.mkcountry(t,2201+k);r=F.ST[t]
            c.ex['ideas']|={z for z,y in(('EU_member',r['eu']),('NATO_member',r['nato']),('CSTO_member',r['csto'])) if y}|{F.PW[t]}|set(r['fac']);c.ex['gov']=(r['gov'] or ['democratic'])[0] if isinstance(r['gov'],list) else r['gov']
            c.ex['extra']=dict(foreign_influence_modifier=r['fi'],foreign_influence_home_continent_modifier=r['fih'],foreign_influence_continent_modifier=r['fic'],foreign_influence_defense_modifier=r['fd'])
            c.v.update(gdp_total=r['gdp'],gdp_per_capita=r['pc'],corporate_tax_rate=r['tax'],interest_rate=3.0,debt_ratio=.5,treasury=50.0,treasury_rate=0.0,domestic_influence_amount=r['dom'],active_projects=0.0)
            A.append(float(c.id))
        for t in F.PW:                      # who has influence there; countries without a stand-in get a number of their own
            c=W.tags.get(t)
            if c is None or c is W.main:continue
            r=F.ST[t];c.arr['influence_array']=[float(W.tags[z].id) if z in W.tags else 9000.+n for n,z in enumerate(r['infl'])];c.arr['influence_array_val']=[float(z) for z in r['inflv']]
    # who belongs to whom on 1 January 2000 (history files of 2.0.3 and 2.1), and the share of its civilian and arms factories that works for the overlord (common/autonomous_states)
    SUBJ={'NKR':('ARM',.35,.65),'HKG':('CHI',0,.75),'MAC':('CHI',0,.75),'FAO':('DEN',0,0),'GRN':('DEN',0,0),'PAL':('ISR',.75,0),'HAM':('PAL',.75,0),'MNT':('SER',0,0),'AFR':('LIB',.25,.25),'RCD':('RWA',.25,.25),'MLC':('UGA',.25,.25),'LEB':('SYR',.5,.5)}
    def subject(W):
        """the player's country starts as somebody's subject: no default, no help from influential countries, but the overlord can be asked"""
        q=W.SUBJ.get(W.main.tag)
        if not W.R['subj'] or q is None:return
        import fdimodel
        W.main.ex['overlord']=q[0];W.main.ex['cicto']=q[1]
        if q[0] not in W.tags and q[0] in fdimodel.FDI.ST:
            r=fdimodel.FDI.ST[q[0]];c=W.mkcountry(q[0],2299);c.v.update(gdp_total=r['gdp'],gdp_per_capita=r['pc'],corporate_tax_rate=r['tax'],interest_rate=3.0,debt_ratio=.5,treasury=1.0,treasury_rate=0.0,domestic_influence_amount=r['dom'],active_projects=0.0)
    infl=()
    def influencers(W):
        """every country with influence in the player's country on day one (history file), so that the scripts can ask it for help; its money comes from fdimodel"""
        import fdimodel
        F=fdimodel.FDI;f=W.D.countries[W.main.tag];W.infl=[]
        if not W.R['infl']:return
        for k,t in enumerate(dict.fromkeys(re.findall(r'influence_array = ([A-Z]{3})\.id',open(f,encoding='utf-8-sig').read()))):
            if t==W.main.tag or t not in F.ST:continue     # two of them (AQY, SHB) do not exist on day one
            c=W.tags.get(t);r=F.ST[t]
            if c is None:
                c=W.mkcountry(t,2301+k);c.ex['ideas']|={z for z,y in(('EU_member',r['eu']),('NATO_member',r['nato']),('CSTO_member',r['csto'])) if y}|set(r['fac']);c.ex['gov']=(r['gov'] or ['democratic'])[0] if isinstance(r['gov'],list) else r['gov']
                c.ex['extra']=dict(foreign_influence_modifier=r['fi'],foreign_influence_home_continent_modifier=r['fih'],foreign_influence_continent_modifier=r['fic'],foreign_influence_defense_modifier=r['fd'])
                c.v.update(gdp_total=r['gdp'],gdp_per_capita=r['pc'],corporate_tax_rate=r['tax'],interest_rate=3.0,debt_ratio=.5,treasury=1.0,treasury_rate=0.0,domestic_influence_amount=r['dom'],active_projects=0.0)
            W.infl.append(t)
    BAIL={'bankruptcy_seek_bailout_from_biggest_influencer':'bankruptcy.1','bankruptcy_seek_bailout_from_second_biggest_influencer':'bankruptcy.2','bankruptcy_seek_bailout_from_overlord':'bankruptcy.5'}
    def weight(W,b,f):
        """ai_chance of an answer: the game adds and multiplies in the order of the file"""
        x=1.0
        for k,o,v in b or []:
            if k in('factor','base'):x=float(v)
            elif k=='modifier':
                tr=[z for z in v if z[0] not in('factor','add')]
                if not tr or W.trig(tr,W.consts)(f):
                    for a,_,z in v:
                        if a=='factor':x*=float(z)
                        elif a=='add':x+=float(z)
        return max(x,0.0)
    def bailask(W,f,n):
        """asks the country with the most (or second most) influence to pay a part of the debt: Millennium Dawn's own decision and events, and the other country answers by the game's own ai_chance"""
        D=W.__dict__.setdefault('_bail',{});me=f.s;W.ansq=W.ansq or [];k=W.__dict__.setdefault('_bailday',{})
        if not D:
            W.bailrng=random.Random(W.rng.random());q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());d={k:v for x in q for k,_,v in x[2]}
            for a in W.BAIL:L={k:v for k,_,v in d[a]};D[a]=(W.trig(L.get('visible',[]),W.consts),W.trig(L['available'],W.consts),W.eff(L['complete_effect'],W.consts))
            for z,_,x in parse(open(W.root+'/events/Econ_events.txt',encoding='utf-8-sig').read()):
                i=[v for a,_,v in x if a=='id'] if z=='country_event' else []
                if i and i[0] in W.BAIL.values():
                    D[i[0]]=[(next((z for a,_,z in o if a=='ai_chance'),[]),W.eff([e for e in o if e[0] not in('name','ai_chance','log')],W.consts)) for o in [v for a,_,v in x if a=='option']]
                    W.evhook[i[0]]=lambda fr,i=i[0]:W.ansq.append((fr.s,i))
        if not W.imfn:W.imfn=collections.Counter()
        if W.day-k.get(n,-999)<367 or not D[n][0](f) or not D[n][1](f):W.warn['bailout asked without the right to it']+=1;return
        k[n]=W.day;W.imfn['asked']+=1;me.ex['decisions'].add(n);W.decq.append((W.day+7,me,n))
        keep=dict(W.tmp),W.root_scope,W.from_scope;W.tmp.clear();W.root_scope=me;D[n][2](f);W.tmp.clear();W.tmp.update(keep[0]);W.root_scope,W.from_scope=keep[1:]
    ansq=()
    def bailanswer(W,c,i):
        me=W.main;W.lendermoney(c.ex['origtag']);keep=dict(W.tmp),W.root_scope,W.from_scope;W.tmp.clear();W.root_scope=c;W.from_scope=me
        try:
            O=[(W.weight(b,Fr(c)),e) for b,e in W._bail[i]];x=W.bailrng.random()*sum(w for w,_ in O);p=0
            for j,(w,e) in enumerate(O):
                x-=w
                if w>0 and x<=0:p=j;break
            W.imfn['yes' if p==0 else 'no']+=1;W.tmp.clear();O[p][1](Fr(c))
        finally:W.tmp.clear();W.tmp.update(keep[0]);W.root_scope,W.from_scope=keep[1:]
    def lendermoney(W,i):
        c=W.tags.get(i);x=W.fdx.cur.get(i) if W.fdx is not None else None
        if c is None or x is None or c is W.main:return
        c.v.update(gdp_total=x['gdp'],gdp_per_capita=x['pc'],corporate_tax_rate=x['ct'],interest_rate=x['int']+7*W.fdx.xdebt[i]/max(x['gdp'],1),debt_ratio=(x['debt']+W.fdx.xdebt[i])/max(x['gdp'],1),treasury=W.fdx.cash.get(i,x['tre']),treasury_rate=x['rate'],
                   potential_income=x['gdp']*.005,potential_expense=x['gdp']*.005-x['rate'])
    # ---- what countries think of each other: 1 January 2000 from the history files (opin.py), then every modifier the scripts add
    OPMOD=None
    def opval(W,a,b):
        t=0.
        for v,d0,dec in W.opm.get((a.ex.get('origtag'),b.ex.get('origtag')),{}).values():
            k=abs(v)-dec*(W.day-d0)/30.4
            if k>0:t+=k if v>0 else -k
        return t
    def opinion(W,a,b):
        if a is None or b is None or a is b or a.kind!='c' or b.kind!='c':return 0.
        import fdimodel
        return max(-300.,min(300.,(fdimodel.FDI.OP or {}).get(f"{a.ex.get('origtag')}>{b.ex.get('origtag')}",0.)+W.opval(a,b)))
    def opadd(W,a,b,n,take=False):
        if World.OPMOD is None:World.OPMOD=json.load(open(SP+'opmod.json'))
        if a is None or b is None or a.kind!='c' or b.kind!='c':return
        L=W.opm.setdefault((a.ex.get('origtag'),b.ex.get('origtag')),{})
        if take:L.pop(n,None)
        elif n in World.OPMOD:
            v,tr,dec=World.OPMOD[n]
            if not tr:L[n]=(v,W.day,dec)
    COAST={}
    def coastset(W):
        if W.root not in World.COAST:World.COAST[W.root]=W.coastal()
        return World.COAST[W.root]
    def coastal(W):
        """states with a harbour or dockyards on the first day"""
        S=set()
        for i,(d,f) in W.D.states.items():
            def has(z):return any(k in('naval_base','dockyard') or (isinstance(y,list) and has(y)) for k,_,y in z)
            if any(k=='buildings' and has(y) for k,_,y in d.get('history',[]) if isinstance(y,list)):S.add(-int(i))
        return S
    def sellers(W):
        W.sell=[];a=W.G.arr.setdefault('enrichment_countries',[])
        for k,(t,(n,made,used,stock)) in enumerate(W.ENRICH.items()):
            if t==W.main.tag or t not in W.D.countries:continue
            c=W.tags.get(t) or W.mkcountry(t,2101+k)
            c.v.update(undamaged_enrichment_facilities=float(n),total_enrichment_facilities=float(n),total_nuclear_reactor_fuel_production=float(made),nuclear_fuel_consumption=float(used),var_reactor_material_stockpile=float(stock));c.v.setdefault('treasury',100.0)
            W.sell.append(c);a.append(float(c.id))
    # ---- modifiers
    def mod(W,s,name,f=None):
        if s is None:return 0.0
        if s.kind=='s':
            t=0.0
            if W._sx is None:
                W._sx={}
                for b,x in W.D.bld.items():
                    for a,z in x['st'].items():W._sx.setdefault(a,{})[b]=z
            q=W._sx.get(name)
            if q:
                for b,n in s.ex['b'].items():
                    z=q.get(b)
                    if z is not None:t+=z*n
            D=s.ex['dyn']
            if D:
                for z in W.dynidx(D).get(name,()):t+=z if z.__class__ is float else s.v.get(z,0.0)
            return t
        if W.mdirty:
            for q in W.countries:q.ex['cache'].clear()
            W.mdirty=False
        c=s.ex['cache']
        if '_' not in c:   # not 'if not c': the number of factories may have been asked first, and then the bonuses of the country were missing
            for i in sorted(s.ex['ideas']):
                for a,z in W.D.ideas.get(i,{}).items():c[a]=c.get(a,0.0)+z
            for i in sorted(s.ex['techs']):
                x=W.D.techs.get(i)
                if x:
                    for a,z in x['mod'].items():c[a]=c.get(a,0.0)+z
            for b in W.BCT:
                n=W.lvl(s,b)
                if n:
                    for a,z in W.D.bld[b]['ct'].items():c[a]=c.get(a,0.0)+z*n
            for a,z in s.ex.get('extra',{}).items():c[a]=c.get(a,0.0)+z
            for d in s.ex.get('decmod',()):
                for a,z in W.decof(d)['mod'].items():c[a]=c.get(a,0.0)+(z(Fr(s)) if callable(z) else z)
            c['_']=1.0
        t=c.get(name,0.0);D=s.ex['dyn']
        if D:
            for z in W.dynidx(D).get(name,()):t+=z if z.__class__ is float else W.dynval(s,z)
        if name in W.STAB:t+=W.stabmod(s,name)
        return t
    _sx=None;_dx=None
    def dynidx(W,D):
        """modifier name -> values (a number or the name of a variable) of all dynamic modifiers in D, in their order"""
        if W._dx is None:W._dx={}
        k=tuple(D);r=W._dx.get(k)
        if r is None:
            r=W._dx[k]={}
            for m in k:
                for a,z in W.D.dyn.get(m,((),{}))[0]:r.setdefault(a,[]).append(float(z) if isnum(z) else z)
        return r
    def dynval(W,s,z):
        if '^' in z:
            a,i=z.split('^');A=s.arr.get(a,[]);i=int(i) if i.isdigit() else -1
            return A[i] if 0<=i<len(A) and isinstance(A[i],float) else 0.0
        if z.startswith('global.'):return W.G.v.get(z[7:],0.0)
        return s.v.get(z,0.0)
    def stabmod(W,s,name):
        if name not in W.STAB:return 0.0
        st=W.stab(s);r=0.0
        good=W.D.static.get('stability_good_modifier',{}).get(name,0);bad=W.D.static.get('stability_bad_modifier',{}).get(name,0)
        if st>0.5:r+=good*(st-.5)*2
        else:r+=bad*(.5-st)*2
        return r
    STAB={'country_productivity_growth_modifier','political_power_factor','industrial_capacity_factory','industrial_capacity_dockyard','consumer_goods_factor'}
    def stab(W,s):
        if s.ex.get('_st'):return s.ex['stab']
        s.ex['_st']=True
        try:r=s.ex['stab']+W.mod(s,'stability_factor')+0.15*s.ex['popu'].get(s.ex['gov'],0.4)+W.R['stab']
        finally:s.ex['_st']=False
        return max(0.0,min(1.0,r))
    # ---- engine numbers
    def lvl(W,s,b):
        if s is None:return 0.0
        if s.kind=='s':return float(s.ex['b'].get(b,0))
        if not W.mdirty:
            c=s.ex['cache'].get('#')
            if c is None:c=s.ex['cache']['#']={}
            t=c.get(b)
            if t is not None:return t
        else:c=None
        t=0
        for x in s.ex['states']:t+=x.ex['b'].get(b,0)
        t=float(s.ex['off'].get(b,0)+t)
        if c is not None:c[b]=t
        return t
    def produced(W,s,r):
        if s is None:return 0.0
        if r=='microchips':
            n=W.lvl(s,'microchip_plant');return n*20*(1+W.mod(s,'local_resources_microchips_factor')) if n else 0.0
        if r=='composites':
            n=W.lvl(s,'composite_plant');return n*20*(1+W.mod(s,'local_resources_composites_factor')) if n else 0.0
        f=max(0,1+W.mod(s,'local_resources_factor')+W.mod(s,f'local_resources_{r}_factor'));c=s.ex['cache'];t=c.get(('p',r))
        if t is not None:
            t*=f
            if r=='rubber':t+=W.lvl(s,'synthetic_refinery')*3
            return t
        t=0.0;m=None
        for x in s.ex['states']:
            b=x.ex['res'].get(r,0.0)
            if b:
                # most states have nothing that changes this: ask only the ones that have (and the first one, so that the name is known)
                if m is None or x.ex['dyn'] or W._sx is None or 'state_resources_factor' in W._sx:m=W.mod(x,'state_resources_factor')
                else:m=0.0
                t+=b*(1+m+0.05*x.ex['b'].get('infrastructure',0))
        c[('p',r)]=t;t*=f
        if r=='rubber':t+=W.lvl(s,'synthetic_refinery')*3
        return t
    def slots(W,s):
        o=s.ex['owner'];n=W.D.scat.get(s.ex['cat'],0)+s.ex['extra'];M=W.mod
        if s.ex['dyn'] or W._sx is None or 'local_building_slots_factor' in W._sx or 'local_building_slots' in W._sx or not W._sl:
            W._sl=True;f=1+M(o,'global_building_slots_factor')+M(s,'local_building_slots_factor')
            return min(80,int(n*f+M(o,'global_building_slots')+M(s,'local_building_slots')))
        return min(80,int(n*(1+M(o,'global_building_slots_factor')+0.0)+M(o,'global_building_slots')+0.0))
    _sl=False
    def cap(W,s,b):
        x=W.D.bld[b];o=s.ex['owner'];t=o.ex['bmax'].get(b)
        if b in W.TECHCAP and b in W.techunlocked():return min(x['max'],t or 0)
        return x['max']
    def techunlocked(W):
        if W._tu is None:W._tu={b for x in W.D.techs.values() for b in x['en']}
        return W._tu
    _tu=None
    BCT=()
    TECHCAP=('infrastructure','internet_station','microchip_plant','composite_plant','synthetic_refinery','rail_terminal','nuclear_reactor','renewable_energy_infra','fossil_powerplant','energy_infrastructure','industrial_infrastructure','enrichment_facility','battery_park')
    def free(W,s,b,cons=False):
        """free levels for building b; shared slots included"""
        x=W.D.bld.get(b)
        if not x:W.unk['building '+b]+=1;return 0
        q=s.ex['q'] if cons else []
        n=W.cap(s,b)-s.ex['b'].get(b,0)-q.count(b)
        if x['shared']:
            H=W._sh
            if H is None:H=W._sh=tuple(z for z in W.D.bld if W.D.bld[z]['shared'])
            k=W.slots(s);B=s.ex['b'].get
            for z in H:k-=B(z,0)
            for z in q:
                if W.D.bld[z]['shared']:k-=1
            if k<n:n=k
        return n
    _sh=None
    def engine(W):
        A=W.atvar;tr=W.triggers;ef=W.effects;E=W.engvar;S=W.engset
        A['modifier']=lambda s,b,f:W.mod(s,b,f)
        A['building_level']=A['non_damaged_building_level']=lambda s,b,f:W.lvl(s,b)
        A['opinion']=lambda s,b,f:W.opinion(s,(W.scopeof(b) or (lambda f:None))(f))
        A['resource_produced']=lambda s,b,f:W.produced(s,b)
        A['resource']=lambda s,b,f:W.balance(s,b)
        A['resource_exported']=lambda s,b,f:W.exported(s,b)
        A['resource_imported']=lambda s,b,f:W.imported(s,b)
        A['resource_consumed']=lambda s,b,f:W.consumed(s,b)
        z=lambda s,b,f:0.0
        ar=lambda q,k=1.0:(lambda s,b,f:s.ex['army'][q].get(b,0.0)*k if s is not None and s.ex.get('army') else 0.0)
        A['num_equipment']=ar('stock');A['num_equipment_in_armies']=ar('army');A['num_equipment_in_armies_k']=ar('army',.001);A['num_deployed_planes_with_type']=ar('air');A['num_battalions_with_type']=ar('bat');A['num_ships_with_type']=ar('ship');A['num_target_equipment_in_armies']=ar('need');A['num_target_equipment_in_armies_k']=ar('need',.001)
        for n in('num_battalions','num_divisions','influence_array','influence_array_val','tech_sharing'):A[n]=z
        A['party_popularity']=lambda s,b,f:s.ex.get('popu',{}).get(b,0.0) if s else 0.0
        A['party_popularity_100']=lambda s,b,f:100*s.ex.get('popu',{}).get(b,0.0) if s else 0.0
        c=lambda fn:(lambda s,f:float(fn(s)) if s else 0.0)
        def cf(s):return W.lvl(s,'industrial_complex')+(math.floor(W.gotciv(s)+1e-6) if W.R['civtrade'] else 0)   # factories gained by trade are counted (seen in a real save: 21 with 9 owned)
        E['num_of_civilian_factories']=c(cf);E['num_of_military_factories']=c(lambda s:W.lvl(s,'arms_factory'));E['num_of_naval_factories']=c(lambda s:W.lvl(s,'dockyard'))
        E['num_of_factories']=c(lambda s:cf(s)+W.lvl(s,'arms_factory')+W.lvl(s,'dockyard'))
        E['num_of_available_civilian_factories']=c(lambda s:W.availciv(s))
        E['political_power']=c(lambda s:s.ex.get('pp',0));S['political_power']=lambda s,x:s.ex.__setitem__('pp',x)
        E['political_power_daily']=c(lambda s:W.ppday(s))
        E['stability']=c(lambda s:W.stab(s));E['war_support']=E['has_war_support']=c(lambda s:s.ex.get('ws',0.5));E['amount_research_slots']=c(lambda s:s.ex['slots'])
        E['state_population_k']=c(lambda s:s.ex['pop']/1000 if s.kind=='s' else 0);E['state_population']=c(lambda s:s.ex['pop'])
        E['fuel_ratio']=c(lambda s:s.ex['fuel']/max(1,W.fuelcap(s)));E['fuel_k']=c(lambda s:s.ex['fuel']/1000);E['max_fuel_k']=c(lambda s:W.fuelcap(s)/1000);E['has_war']=c(lambda s:0);E['num_controlled_states']=E['num_owned_controlled_states']=E['num_owned_states']=c(lambda s:len(s.ex['states']))
        E['infrastructure_level']=c(lambda s:W.lvl(s,'infrastructure'))
        E['manpower_k']=c(lambda s:W.men(s)/1000);E['num_armies']=c(lambda s:0)
        E['num_divisions']=c(lambda s:s.ex['army']['div'][0] if s.ex.get('army') else 0);E['num_battalions']=c(lambda s:sum(s.ex['army']['bat'].values()) if s.ex.get('army') else 0)
        if W.R['army']:E['manpower']=c(W.men)
        # triggers
        def T(n,fn):tr[n]=fn
        T('is_debug',lambda o,v,c:(lambda f:v!='yes'));T('is_ai',lambda o,v,c:(lambda f:f.s.ex.get('ai',True)==(v=='yes')))
        T('has_idea',lambda o,v,c:(lambda f:v in f.s.ex.get('ideas',())));T('has_tech',lambda o,v,c:(lambda f:v in f.s.ex.get('techs',())));T('is_researching_technology',lambda o,v,c:(lambda f:any(x[0]==v for x in f.s.ex.get('lab',()))))
        def tagt(o,v,c):
            return lambda f:f.s.ex.get('origtag')==v
        T('original_tag',tagt);T('tag',tagt)
        T('has_government',lambda o,v,c:(lambda f,q=W.scopeof(v):f.s.ex.get('gov')==(q(f).ex.get('gov') if q(f) is not None else None)) if v in('ROOT','PREV','FROM','THIS') or (len(v)==3 and v.isupper()) else (lambda f:f.s.ex.get('gov')==v))
        T('has_elections',lambda o,v,c:(lambda f:f.s.ex.get('elec',True)==(v=='yes')))
        T('has_dlc',lambda o,v,c:(lambda f:True));T('has_game_rule',lambda o,v,c:(lambda f,r=gamerule(W.root,v):r and W.R.get('gamerules',True)));T('has_completed_focus',lambda o,v,c:(lambda f:v in f.s.ex.get('focus',())))
        T('has_dynamic_modifier',lambda o,v,c:(lambda f,m=dct(v,'modifier'):m in f.s.ex['dyn']))
        T('has_active_mission',lambda o,v,c:(lambda f:v in f.s.ex.get('missions',())))
        T('has_decision',lambda o,v,c:(lambda f:v in f.s.ex.get('decisions',())))
        def cmp(fn):
            def z(o,v,c):
                if v in('yes','no'):return lambda f:bool(fn(f.s))==(v=='yes')
                g=W.val(v,c)
                if o=='<':return lambda f:fn(f.s)<g(f)
                if o=='>':return lambda f:fn(f.s)>g(f)
                return lambda f:abs(fn(f.s)-g(f))<1e-6
            return z
        for g_ in('democratic','communism','fascism','neutrality','nationalist'):T(g_,cmp(lambda s,g_=g_:s.ex.get('popu',{}).get(g_,0.0)))
        T('has_resistance',lambda o,v,c:(lambda f:('rv' in f.s.ex)==(v!='no')));T('compliance',cmp(lambda s:s.ex.get('rv',(0,0))[0]));T('resistance',cmp(lambda s:s.ex.get('rv',(0,0))[1]))
        T('has_stability',cmp(lambda s:W.stab(s)));T('has_war_support',cmp(lambda s:s.ex['ws']));T('has_political_power',cmp(lambda s:s.ex['pp']))
        T('num_of_civilian_factories',cmp(cf));T('num_of_military_factories',cmp(lambda s:W.lvl(s,'arms_factory')));T('num_of_naval_factories',cmp(lambda s:W.lvl(s,'dockyard')));T('num_of_factories',cmp(lambda s:cf(s)+W.lvl(s,'arms_factory')+W.lvl(s,'dockyard')))
        T('is_neighbor_of',lambda o,v,c:(lambda f:False))   # the few other countries of the simulator are oil sellers far away
        T('num_of_available_civilian_factories',cmp(lambda s:W.availciv(s)));T('fuel_ratio',cmp(lambda s:s.ex['fuel']/max(1,W.fuelcap(s))));T('has_fuel',cmp(lambda s:s.ex['fuel']));T('num_of_controlled_states',cmp(lambda s:len(s.ex['states'])))
        T('amount_research_slots',cmp(lambda s:s.ex['slots']));T('threat',cmp(lambda s:W.G.v['threat']));T('difficulty',cmp(lambda s:2))
        T('is_subject',lambda o,v,c:(lambda f:(f.s.ex.get('overlord') is not None)==(v!='no')))
        for n in('has_war','is_in_faction','has_capitulated','is_faction_leader','has_civil_war','is_staging_coup','is_major','has_intelligence_agency','is_puppet','is_guaranteed_by_others','has_volunteers','is_lend_leasing','is_justifying_wargoal_against','has_manpower_for_recruit_change_to'):
            T(n,lambda o,v,c:(lambda f:v=='no'))
        def hasop(o,v,c):
            d={a:(op,z) for a,op,z in v};q=W.scopeof(d['target'][1]);op,z=d.get('value',('>','-999'));g=W.val(z,c)
            if not W.R.get('fdi2'):return lambda f:True
            return (lambda f:W.opinion(f.s,q(f))<g(f)) if op=='<' else (lambda f:W.opinion(f.s,q(f))>g(f))
        def facw(o,v,c):
            q=W.scopeof(v)
            if not W.R.get('fdi2') or q is None:return lambda f:False
            import fdimodel
            def h(f):
                a,b=f.s,q(f)
                if a is None or b is None or a is b:return False
                a,b=a.ex.get('origtag'),b.ex.get('origtag');return any(a in z and b in z for z in(fdimodel.NATO,fdimodel.CSTO))
            return h
        for n in('has_wargoal_against','strength_ratio'):T(n,lambda o,v,c:(lambda f:False))   # no wars here: nobody has a reason for one (wartest.py sets these by hand)
        T('has_war_with',lambda o,v,c:(lambda f:False));T('is_in_faction_with',facw);T('is_subject_of',lambda o,v,c:(lambda f,q=W.scopeof(v):q is not None and f.s.ex.get('overlord') is not None and W.tags.get(f.s.ex['overlord']) is q(f)));T('is_puppet_of',lambda o,v,c:(lambda f:False));T('has_opinion',hasop)
        T('enemies_strength_ratio',cmp(lambda s:W.ENEMY));T('surrender_progress',cmp(lambda s:0.0))
        T('has_subject',lambda o,v,c:(lambda f:False));T('has_trait',lambda o,v,c:(lambda f:False));T('has_character',lambda o,v,c:(lambda f:False));T('is_special_project_completed',lambda o,v,c:(lambda f:v.replace('sp:','') in f.s.ex.get('sp',())))
        def exists(o,v,c):
            if v in('yes','no'):return lambda f:(f.s is not None)==(v=='yes')
            q=W.scopeof(v);return lambda f:bool(q and q(f))
        T('exists',exists);T('country_exists',exists)
        T('has_capitulated',lambda o,v,c:(lambda f:v=='no'))
        def dat(o,v,c):
            p=[int(x) for x in v.split('.')];x=p[0]*365+(p[1]-1)*30.4+(p[2] if len(p)>2 else 1)
            return lambda f:(W.now()<x) if o=='<' else (W.now()>x)
        T('date',dat)
        T('has_added_tension_amount',lambda o,v,c:(lambda f:(0<float(v)) if o=='<' else (0>float(v))))
        def isst(o,v,c):
            q=W.scopeof(v);return lambda f:(q(f) if q else None) is f.s.ex.get('owner')
        T('is_controlled_by',isst);T('is_owned_by',isst);T('is_core_of',lambda o,v,c:(lambda f:True));T('is_capital',lambda o,v,c:(lambda f:(f.s is W.main.ex.get('capital'))==(v=='yes')));T('is_owned_and_controlled_by',isst)
        # who owns which state in 2000; the simulator only changes the player's own states
        if not hasattr(W.D,'sowner'):W.D.sowner={int(i):next((z for a,_,z in d.get('history',[]) if a=='owner'),None) for i,(d,f_) in W.D.states.items()}
        alive=set(W.D.sowner.values())
        def owns(s,i):
            if s is None:return False
            if s is W.main:return any(x.id==-i for x in s.ex['states'])
            return W.D.sowner.get(i)==s.ex.get('origtag') and not any(x.id==-i for x in W.main.ex['states'])
        def ownt(o,v,c):
            if str(v).isdigit():i=int(v);return lambda f:owns(f.s,i)
            q=W.scopeof(v)
            if q:return lambda f:bool(q(f)) and getattr(q(f),'kind','')!='c' and q(f).ex.get('owner') is f.s
            g=W.val(v,c);return lambda f:owns(f.s,abs(int(num0(g(f)))))
        num0=lambda x:x.id if hasattr(x,'id') else x or 0
        for n in('owns_state','controls_state','has_full_control_of_state'):T(n,ownt)
        T('owns_any_state_of',lambda o,v,c:(lambda f,L=[int(z[0]) for z in v if str(z[0]).isdigit()]:any(owns(f.s,i) for i in L)))
        T('is_fully_controlled_by',isst);T('is_claimed_by',lambda o,v,c:(lambda f:False))
        REG=W.REGION() if W.R.get('historical',True) else {}
        cont=dict(europe='eu',asia='as',south_america='sa',north_america='na',africa='af',australia='oc',middle_east='me')
        T('is_on_continent',lambda o,v,c:(lambda f:REG.get((f.s if f.s.kind=='c' else f.s.ex['owner']).ex.get('origtag'))==cont.get(v,v)))
        def samec(o,v,c):
            q=W.scopeof(v);return lambda f:bool(q(f)) and REG.get(f.s.ex.get('origtag'))==REG.get(q(f).ex.get('origtag'))
        T('is_on_same_continent_as',samec)
        T('is_historical_focus_on',lambda o,v,c:(lambda f:bool(W.R.get('historical',True))==(v=='yes')))
        def startd(o,v,c):
            p=[int(x) for x in v.split('.')];y=(2000,1,1);return (lambda f:y<tuple(p)) if o=='<' else (lambda f:y>tuple(p))
        T('has_start_date',startd);T('TAG',tagt)
        T('num_of_civilian_factories_available_for_projects',cmp(lambda s:W.availciv(s)))
        T('has_manpower',cmp(lambda s:.02*sum(x.ex['pop'] for x in s.ex['states'])));T('command_power',cmp(lambda s:60.0))
        def sized(fn):
            def z(o,v,c):
                d={a:(op,q) for a,op,q in v}
                if 'size' not in d:return lambda f:False
                g=W.val(d['size'][1],c);op=d['size'][0];return (lambda f:fn(f.s)<g(f)) if op=='<' else (lambda f:fn(f.s)>g(f))
            return z
        T('has_army_manpower',sized(lambda s:.004*sum(x.ex['pop'] for x in s.ex['states'])))
        def equip(o,v,c):
            L=[(op,W.val(q,c)) for a,op,q in v]
            if W.R.get('stock'):   # the real stock of the start (tests of the weapon-sales advice); normally every weapon counts as 1000
                import army;U=army.units(W.root);A=[U.ar(a) for a,_,_ in v];have=lambda f,e:f.s.ex.get('army',{}).get('stock',{}).get(e,0)
                return lambda f:all((have(f,e)>g(f)) if op=='>' else (have(f,e)<g(f)) for (op,g),e in zip(L,A))
            return lambda f:all((op=='>')==(g(f)<1000) for op,g in L)
        T('has_equipment',equip);T('not_tooltip',lambda o,v,c:(lambda f,t=W.trig(v,c) if isinstance(v,list) else W.trig1(v,'=','yes',c):not t(f)))
        def nd(o,v,c):
            d={a:(op,q) for a,op,q in v};b=d['building'][1];op,q=d['level'];g=W.val(q,c);return lambda f:(f.s.ex['b'].get(b,0)>g(f)) if op=='>' else (f.s.ex['b'].get(b,0)<g(f))
        T('non_damaged_building_level',nd)
        def cexists(o,v,c):
            if v in('yes','no'):return lambda f:(f.s is not None)==(v=='yes')
            q=W.scopeof(v);return lambda f:v in alive or bool(q and q(f))
        T('country_exists',cexists)
        T('state',lambda o,v,c:(lambda f:f.s.id==-int(v)));T('is_coastal',lambda o,v,c:(lambda f:(f.s.id in W.coastset())==(v=='yes')))
        T('is_in_home_area',lambda o,v,c:(lambda f:v=='yes'));T('impassable',lambda o,v,c:(lambda f:v=='no'))
        def fbs(o,v,c):
            d={a:(op,z) for a,op,z in v};b=d['building'][1];op,n=d.get('size',('>','0'));g=W.val(n,c);cons=d.get('include_constructions',('','no'))[1]=='yes'
            lock=d.get('include_locked',('','no'))[1]=='yes'
            if op=='>':return lambda f:W.free(f.s,b,cons)>g(f)
            if op=='<':return lambda f:W.free(f.s,b,cons)<g(f)
            return lambda f:W.free(f.s,b,cons)==g(f)
        T('free_building_slots',fbs)
        for b in W.D.bld:
            T(b,(lambda b:(lambda o,v,c:cmp(lambda s:W.lvl(s,b))(o,v,c)))(b))
        T('state_population',cmp(lambda s:s.ex['pop']));T('state_population_k',cmp(lambda s:s.ex['pop']/1000))
        T('has_resources_in_country',lambda o,v,c:(lambda f:False));T('ideology',lambda o,v,c:(lambda f:False))
        T('can_build_railway',lambda o,v,c:(lambda f:False));T('any_province_building_level',lambda o,v,c:(lambda f:False));T('is_character',lambda o,v,c:(lambda f:False))
        T('custom_trigger_tooltip',lambda o,v,c:W.trig([z for z in v if z[0]!='tooltip'],c))
        # effects
        def F(n,fn):ef[n]=fn
        def addidea(s,i):
            if i in s.ex['ideas']:return
            cat,law=W.D.cat.get(i,(None,False))
            if cat is None:
                W.warn['idea '+i]+=1
                if W.TRACEIDEA:print("IDEA",i,W.day,W.reason,sorted(W.main.ex["ideas"])[:0],[l for _,l in W.logs[-4:]])
                return
            if law:
                for j in [j for j in s.ex['ideas'] if W.D.cat[j][0]==cat]:remidea(s,j)
            s.ex['ideas'].add(i);W.mdirty=True
            if i in W.D.onadd:
                b,c=W.D.onadd[i];k='ADD:'+i
                if k not in W.cE:W.cE[k]=W.eff(b,{**W.consts,**c})
                W.cE[k](Fr(s))
        def remidea(s,i):
            if i in s.ex['ideas']:
                s.ex['ideas'].discard(i);W.mdirty=True
                if i in W.D.onrem:
                    b,c=W.D.onrem[i];k='REM:'+i
                    if k not in W.cE:W.cE[k]=W.eff(b,{**W.consts,**c})
                    W.cE[k](Fr(s))
        W.addidea,W.remidea=addidea,remidea
        W.addidea=addidea;W.remidea=remidea
        def names(v):return [v] if isinstance(v,str) else [a if o is None else z for a,o,z in v]
        F('add_ideas',lambda o,v,c:(lambda f,n=names(v):[addidea(f.s,W.res(i,f)) for i in n if f.s.kind=='c']))
        F('remove_ideas',lambda o,v,c:(lambda f,n=names(v):[remidea(f.s,W.res(i,f)) for i in n]))
        def swap(o,v,c):
            d={a:z for a,_,z in v}
            def h(f):remidea(f.s,W.res(d['remove_idea'],f));addidea(f.s,W.res(d['add_idea'],f))
            return h
        F('swap_ideas',swap)
        def timed(o,v,c):
            d={a:z for a,_,z in v};g=W.val(d.get('days','365'),c)
            def h(f):
                addidea(f.s,d['idea']);f.s.ex['timed'][d['idea']]=W.day+g(f)
            return h
        F('add_timed_idea',timed)
        def pp(o,v,c):
            g=W.val(v,c)
            def h(f):f.s.ex['pp']=min(2500,max(-300,f.s.ex['pp']+g(f)));W.ppspent[W.reason]+=g(f)
            return h
        W.ppspent=collections.Counter();W.reason=''
        F('add_political_power',pp)
        def dynadd(o,v,c):
            d={a:z for a,_,z in v};m=d['modifier'];g=W.val(d['days'],c) if 'days' in d else None
            def h(f):
                f.s.ex['dyn'][m]=(W.day+g(f)) if g else None
                if f.s.kind=='s':W.mdirty=True
            return h
        def dynrem(o,v,c):
            m=dct(v,'modifier')
            def h(f):
                f.s.ex['dyn'].pop(m,None)
                if f.s.kind=='s':W.mdirty=True
            return h
        F('add_dynamic_modifier',dynadd);F('remove_dynamic_modifier',dynrem)
        def settech(o,v,c):
            ts=[(a,z) for a,_,z in v if a!='popup']
            def h(f):
                for a,z in ts:
                    if z!='0':W.learn(f.s,a)
            return h
        F('set_technology',settech)
        def rv(i,sg):return lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex['rv'].__setitem__(i,max(0,min(100,f.s.ex['rv'][i]+g(f)))) if 'rv' in f.s.ex else None)
        F('add_compliance',rv(0,1));F('add_resistance',rv(1,1))
        F('set_stability',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('stab',g(f))));F('add_stability',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('stab',max(0,min(1,f.s.ex['stab']+g(f))))))
        F('set_war_support',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('ws',g(f))));F('add_war_support',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('ws',max(0,min(1,f.s.ex['ws']+g(f))))))
        F('set_politics',lambda o,v,c:(lambda f,r=[z for a,_,z in v if a=='ruling_party']:(f.s.ex.__setitem__('gov',r[0]) if r else None,f.s.ex.__setitem__('elec',not any(a=='elections_allowed' and z=='no' for a,_,z in v)))))
        F('set_popularities',lambda o,v,c:(lambda f:f.s.ex.__setitem__('popu',{a:float(z)/100 for a,_,z in v if isnum(z)})))
        F('set_research_slots',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('slots',int(g(f)))));F('add_research_slot',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('slots',f.s.ex['slots']+int(g(f)))))
        F('activate_mission',lambda o,v,c:(lambda f:f.s.ex['missions'].add(v)));F('remove_mission',lambda o,v,c:(lambda f:f.s.ex['missions'].discard(v)))
        def addt(o,v,c):
            d={k:x for k,_,x in v};g=W.val(d['days'],c);m=d['mission']
            def h(f):
                if m=='MD_incoming_revolt' and W.rvday is not None:W.rvday+=g(f)
                elif m=='MD_incoming_protest_movement' and W.pmday is not None:W.pmday+=g(f)
            return h
        F('add_days_mission_timeout',addt)
        F('activate_decision',lambda o,v,c:(lambda f:W.imfask(f) if v=='bankruptcy_seek_bailout_from_imf' else W.imfloan(f) if v=='bankruptcy_cheap_loans_from_imf' else W.bailask(f,v) if v in W.BAIL else W.facdecide(f.s,v) if v in W.facdecs() or W.natdec(v) else (f.s.ex['decisions'].add(v),W.decq.append((W.day+90,f.s,v)))));F('remove_decision',lambda o,v,c:(lambda f:f.s.ex['decisions'].discard(v)))
        def csp(o,v,c):
            n=(v if isinstance(v,str) else {a:z for a,_,z in v}.get('project','')).replace('sp:','')
            def h(f):
                f.s.ex.setdefault('sp',set()).add(n)
                if n=='sp_nuclear_energy':f.s.v['var_reactor_material_stockpile']=300.0;f.s.flags['enabled_nuclear_reactor_fuel_production']=(1.0,1e9)   # its country_effects run too (effects_documentation.md)
            return h
        F('complete_special_project',csp)
        F('set_capital',lambda o,v,c:None)
        F('add_manpower',lambda o,v,c:None)
        F('add_fuel',lambda o,v,c:(lambda f,g=W.val(v,c):W.fueladd(f.s,g(f))));F('set_fuel_ratio',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('fuel',g(f)*W.fuelcap(f.s))))
        F('set_fuel',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('fuel',g(f))))
        def abc(o,v,c):
            d={a:z for a,_,z in v};b=d['type'];n=W.val(d.get('level','1'),c);inst=d.get('instant_build','no')=='yes'
            def h(f):
                k=int(n(f))
                for _ in range(k):
                    if inst:f.s.ex['b'][b]+=1;W.mdirty=True
                    else:
                        if b not in W.D.bld:W.warn['build '+b]+=1;return
                        if W.free(f.s,b,True)<=0:W.warn['overfull '+b]+=1
                        f.s.ex['q'].append(b);W.queue.append([f.s,b,0.0]);W.ordered[b]+=1
            return h
        W.natl={};W.decq=[];W.queue=[];W.ordered=collections.Counter();W.built=collections.Counter()
        F('add_building_construction',abc)
        F('add_extra_state_shared_building_slots',lambda o,v,c:(lambda f,g=W.val(v,c):f.s.ex.__setitem__('extra',f.s.ex['extra']+int(g(f)))))
        F('add_resource',lambda o,v,c:None)
        F('set_state_category',lambda o,v,c:(lambda f:f.s.ex.__setitem__('cat',v) if f.s.kind=='s' and v in W.D.scat else None))
        def offs(o,v,c):
            d={a:z for a,_,z in v};b=d['type'];n=W.val(d.get('level','1'),c)
            def h(f):f.s.ex['off'].update({b:int(n(f))});W.mdirty=True
            return h
        F('add_offsite_building',offs)
        def imp(o,v,c):
            d={a:z for a,_,z in v};n=W.val(d.get('amount','8'),c);r=d['resource'];ex=W.scopeof(d['exporter']) or W.val(d['exporter'],c)
            def h(f):
                e=ex(f);e=e if isinstance(e,Scope) else W.ids.get(e);a=n(f)
                if e is None:W.warn['import without exporter']+=1;return
                room=W.produced(e,r)*min(1,W.mod(e,'min_export'))-(W.sold(e,r) if W.R['lawexport'] else W.exported(e,r))
                if room<a-1e-6:W.warn['import more than offered '+r]+=1;a=max(0,room)
                f.s.ex.setdefault('imp',{});f.s.ex['imp'][r]=f.s.ex['imp'].get(r,0)+a;e.ex.setdefault('sold',{});e.ex['sold'][r]=e.ex['sold'].get(r,0)+a;W.imports[r]+=1
            return h
        W.imports=collections.Counter();F('create_import',imp)
        W.events=collections.Counter()
        def ev(o,v,c):
            i=v if isinstance(v,str) else {a:z for a,_,z in v}['id']
            def h(f):
                W.events[i]+=1
                if i in W.evhook:W.evhook[i](f)
            return h
        W.evhook={}
        def edu(f):
            for n in('EDU_check_education_spending','update_literacy_rate_event'):W.fx(n)(f)
        def edulost(f):f.s.flags.pop('education_mechanic',None);f.s.flags['EDU_cleared_previously']=(1.0,1e9)
        def edugain(f):f.s.flags.pop('EDU_cleared_previously',None);f.s.flags['education_mechanic']=(1.0,1e9);W.fx('EDU_update_education_idea_DYNMOD')(f)
        if W.R['clock']:W.evhook.update({'education_literacy_pulse.1':edu,'education.1':edulost,'education.2':edugain})
        F('country_event',ev);F('news_event',lambda o,v,c:None)
        def meta(o,v,c,trig=False):
            d={a:z for a,_,z in v};text=d['text'];par={a:z.strip('"') for a,_,z in v if a not in('text','debug') and isinstance(z,str)};cache={}
            def one(p):
                m=re.fullmatch(r'\[\?([^\]]+)\.GetTokenKey\]',p)
                if m:
                    g=W.val(m[1],c);return lambda f:str(getattr(g(f),'name',g(f)))
                m=re.fullmatch(r'\[\?(?:var:)?([^\]|]+)\.GetTag\]',p)
                if m:
                    g=W.val(m[1],c)
                    def tg(f):
                        x=g(f);x=x if isinstance(x,Scope) else W.ids.get(x);return x.tag if x else 'XXX'
                    return tg
                m=re.fullmatch(r'\[\?([^\]|]+)(\|.*)?\]',p)
                if m:
                    g=W.val(m[1],c);return lambda f:f'{g(f):g}'
                return lambda f:p
            P={a:one(z) for a,z in par.items()}
            def sub(t,q):
                if isinstance(t,list):return [(sub(a,q) if a else a,b,sub(z,q)) for a,b,z in t]
                if isinstance(t,str):
                    for a,z in q.items():t=t.replace('['+a+']',z)
                return t
            def h(f):
                q={a:g(f) for a,g in P.items()};k=tuple(sorted(q.items()))
                if k not in cache:cache[k]=(W.trig if trig else W.eff)(sub(text,q),c)
                if trig:return bool(cache[k](f)) if cache[k] else True
                if cache[k]:cache[k](f)
            return h
        F('meta_effect',meta);T('meta_trigger',lambda o,v,c:meta(o,v,c,True))
        def oob(k):return lambda o,v,c:(lambda f:f.s.ex.setdefault('oob',{}).__setitem__(k,v.strip('"')) if isinstance(v,str) else None)
        F('set_oob',oob('land'));F('oob',oob('land'));F('set_naval_oob',oob('navy'));F('set_air_oob',oob('air'));F('load_oob',lambda o,v,c:(lambda f:f.s.ex.setdefault('oob',{}).__setitem__('load '+v.strip('"'),v.strip('"')) if isinstance(v,str) else None))
        def gear(o,v,c):
            x=[(a,b,c.get(z,z) if isinstance(z,str) else z) for a,b,z in v]
            def h(f):
                if f.s.ex.get('army') is None:f.s.ex.setdefault('gear',[]).append(x)
                else:
                    import army;army.units(W.root).stock(x,f.s.ex['army'])
            return h
        F('add_equipment_to_stockpile',gear)
        def opm(back,take):
            def z(o,v,c):
                d={a:y for a,_,y in v};q=W.scopeof(d.get('target','')) if isinstance(d.get('target'),str) else None;n=d.get('modifier')
                if q is None or not isinstance(n,str):return None
                return (lambda f:W.opadd(q(f),f.s,n,take)) if back else (lambda f:W.opadd(f.s,q(f),n,take))
            return z
        if W.R.get('fdi2'):F('add_opinion_modifier',opm(0,0));F('remove_opinion_modifier',opm(0,1));F('reverse_add_opinion_modifier',opm(1,0))
        for n in ('force_update_dynamic_modifier','force_update_map_mode','add_opinion_modifier','remove_opinion_modifier','reverse_add_opinion_modifier','set_cosmetic_tag','set_oob','set_naval_oob','set_air_oob','set_convoys','add_relation_modifier','give_guarantee','diplomatic_relation','create_faction','add_to_faction','set_party_name','set_popularities','add_popularity','create_country_leader','recruit_character','set_rule','add_equipment_to_stockpile','create_equipment_variant','add_tech_bonus','unlock_decision_tooltip','add_namespace','capital','oob','puppet','set_autonomy','load_oob','complete_national_focus','unlock_national_focus','show_ideas_tooltip','add_to_tech_sharing_group','create_intelligence_agency','upgrade_intelligence_agency','declare_war_on','create_dynamic_country','set_state_name','set_province_name','army_experience','navy_experience','air_experience','add_command_power','add_cic','add_threat','scoped_play_song','play_song','if','goto_state','add_province_modifier','set_nationality','add_core_of','add_claim_by','modify_equipment_bonus','add_breakthrough_points','add_scientist_trait','generate_scientist_character','add_mio_funds','add_mastery','set_grand_doctrine','set_sub_doctrine','add_history_entry','add_ace','set_variable_to_random_','add_state_modifier','remove_state_modifier','add_design_template_bonus','set_party_rule','set_keyed_oob','starting_train_buffer','set_truck_buffer','inherit_technology'):
            ef.setdefault(n,lambda o,v,c:None)
        def free(f):
            m=W.main
            if m.ex.pop('overlord',None) is not None:m.ex['cicto']=0;W.mdirty=True
        def endp(o,v,c):
            q=W.scopeof(v);return lambda f:free(f) if q is not None and q(f) is W.main else None
        def setaut(o,v,c):
            d={a:z for a,_,z in v if isinstance(z,str)};q=W.scopeof(d.get('target','?'));x='autonomy_free' in (d.get('autonomy_state'),d.get('autonomous_state'));return lambda f:free(f) if x and q is not None and q(f) is W.main else None
        F('end_puppet',endp);F('set_autonomy',setaut)
    def res(W,i,f):
        if i.startswith('token:'):return i[6:]
        if i.startswith('var:'):x=W.val(i[4:])(f);return str(x)
        return i
    def learn(W,s,t):
        if t in s.ex['techs']:return
        x=W.D.techs.get(t);s.ex['techs'].add(t);W.mdirty=True
        if x:
            for b,l in x['en'].items():s.ex['bmax'][b]=max(s.ex['bmax'].get(b,0),l)
    def now(W):return W.date0*365+W.day
    # ---- start
    def history(W,tag):
        f=W.D.countries[tag];me=W.main;me.ex['bmax']={}
        t=parse(open(f,encoding='utf-8-sig',errors='replace').read());c={k:v for k,_,v in t if k and k[0]=='@'}
        blk=[x for x in t if x[0] and not re.match(r'\d+\.\d+\.\d+$',x[0]) and x[0][0]!='@']
        cap=[z for a,_,z in t if a=='capital']
        me.ex['capital']=W.ids.get(-int(cap[0])) if cap and cap[0].isdigit() else me.ex['states'][0]
        me.ex['capital']=me.ex['capital'] or me.ex['states'][0]
        for cat,i in W.D.defcat.items():me.ex['ideas'].add(i)
        W.eff(blk,c)(Fr(me))
        for k,_,b in t:
            m=re.match(r'(\d+)\.(\d+)\.(\d+)$',k or '')
            if m and int(m[1])<=W.year and isinstance(b,list):
                W.eff(b,c)(Fr(me))
        W.histunk=W.unk.copy();W.unk.clear()
    INFCAP=None
    def startup(W):
        if W.R.get('migrate'):manycountries(W)
        if W.R['army']:W.muster(W.main)
        me=W.main;R=lambda n:W.run(n,me) if n in W.E else W.warn.__setitem__('no effect '+n,1)
        W.G.v['world_population']=0.0;W.G.v['cumulative_world_productivity']=0.0
        me.v.setdefault('int_investments',0.0)
        if 'setup_spending_ladders' in W.E:R('setup_spending_ladders')
        for n in('set_initial_cost_resources','init_investment_system','setup_initial_expected_spending_by_party','setup_ruling_party_idea_tokens'):
            if n in W.E:R(n)
        W.renew()
        if 'setup_employment_variables' in W.E:R('setup_employment_variables')
        R('setup_starting_world_productivity');v=me.v
        W.run('productivity_growth_country_display_effect',me) if 'productivity_growth_country_display_effect' in W.E else None
        # population-weighted productivity for the first converge value
        pop=sum(s.ex['pop'] for s in me.ex['states']);op=sum(s.v.get('productivity_state_var',0)*s.ex['pop'] for s in me.ex['states'])/pop
        v['gdpc_converging_var']=max(2,op*.05)
        for n in('cyber_nation_startup','set_law_vars','currency_startup'):
            if n in W.E:R(n)
        # Millennium Dawn 2.1 starts nobody above 50% (2.0.3 has no such limit)
        if W.INFCAP is None:
            t=open(W.D.root+'/common/on_actions/00_on_actions.txt',encoding='utf-8-sig',errors='replace').read()
            i=t.find('array = year_quarter_inflation_tracker value = inflation_rate_var size = 4');World.INFCAP=0.5 if 'inflation_rate_var > 0.50' in t[max(0,i-400):i] else 99
        v['inflation_rate_var']=min(v.get('inflation_rate_var',0.0),W.INFCAP)
        # on_startup fills the four quarters of the inflation average with the starting inflation
        W.eff([('resize_array','=',[('array','=','year_quarter_inflation_tracker'),('value','=','inflation_rate_var'),('size','=','4')])],{})(Fr(me))
        for n in('calculate_inflation_effects','ingame_update_setup'):
            if n in W.E:R(n)
        v['gdpc_converging_var']=v.get('gdp_per_capita',0.0)
        R('productivity_growth_effect')
        if v['gdp_total']<8:v['debt']=v.get('debt',0)*.0125;R('ingame_update_setup')
        for n in('calculate_expected_spending','microchip_startup'):
            if n in W.E:R(n)
        me.ex['dyn'].setdefault('inflation_dynamic_modifier',None);me.ex['dyn'].setdefault('currency_effects_modifier',None)
        for n in('AGRI_plant_the_seeds','EDU_learn_your_ABCs_with_dread'):
            if n in W.E:R(n)
        me.arr['project_build_amount']=[1.0]
        v['last_quarter_gdp_total']=v['gdp_total'];v['last_quarter_gdpc_total']=v['gdp_per_capita']
        if W.R['clock']:W.firstday()
        W.rank();W.weekly_core();W.monthly_core()
    # what the first list of routines above leaves out, in the order of 00_on_actions.txt on_startup
    FIRST=('setup_global_arrays','setup_coalition_idea_tokens','market_set_starting_values','calculate_influence_percentage','startup_politics','setup_init_factions','update_neighbors_effects','economic_cycle_drift_popularity','recalculate_law_desires','set_static_state_modifier_on_game_start','init_auto_influence_array','IP_idea_configuration')
    def firstday(W):
        me=W.main;W.G.arr['states']=[float(s.id) for s in me.ex['states']]
        def r(n):
            if n in W.E:
                W.tmp.clear()
                try:W.run(n,me)
                except Exception as e:W.warn[f'first day {n}: {type(e).__name__} {str(e)[:60]}']+=1
            else:W.warn['no effect '+n]+=1
        if W.R['facdec']:W.G.v['monthly_internal_faction_tick_rate']=.5
        for n in W.FIRST:r(n)
        if 'set_cartel_nation' in W.T and W.trig([('set_cartel_nation','=','yes')],W.consts)(Fr(me)) and me.ex['origtag']!='HOL':me.flags['is_cartel_nation']=(1.0,1e9);r('calculate_cartel_penalty')
        if W.R['un']:
            W.unlost=[];W.unhad={k:(me.tag,) if W.flag(me,f'is_getting_{k}_subsidies') else () for k in W.UNB};W.G.v['general_operating_budget_contribute_percent']=.0001;W.G.v['target_const_speed_mod']=W.UNLIM['speed'];W.G.v['target_research_speed_mod']=W.UNLIM['research'];W.G.v['target_civ_count']=W.UNLIM['civ'];W.G.v['world_productivity_target']=W.UNLIM['prod']
            for n in('calcluate_program_distributions','calculate_un_program_budgets'):W.E[n]=([],{})   # done by unweek(), which knows the other countries
            r('un_recog_setup_check');r('ingame_update_setup');W.unpay();W.unweek()
        for n in('set_country_group_flags','calculate_starting_utility_stockpile','on_startup_international','ingame_update_setup','research_slot_init_for_country'):r(n)
        W.slotdec()
    def slotdec(W):
        """the two decisions that give a research slot, with Millennium Dawn's own reward (a slot costs 0.4 % of the GDP)"""
        if World.SLOTDEC is None:
            World.SLOTDEC={}
            for f in glob.glob(W.root+'/common/decisions/*.txt'):
                t=open(f,encoding='utf-8-sig',errors='replace').read()
                if 'gdp_c_gain_slot' not in t:continue
                for k,_,b in parse(t):
                    if not isinstance(b,list):continue
                    for n,_,x in b:
                        if n in('gdp_gain_slot','gdp_c_gain_slot') and isinstance(x,list):World.SLOTDEC[n]=[z for a,_,z in x if a=='remove_effect'][0]
        for n,z in World.SLOTDEC.items():W.E['dec_'+n]=(z,{})
    SLOTDEC=None
    # ---- decisions of the internal factions (common/decisions/Internal Factions.txt): start effect, modifier while they run, end effect
    FACDEC=None
    def facdecs(W):
        if not W.R['facdec']:return {}
        if World.FACDEC is None:
            World.FACDEC={}
            for k,_,b in parse(open(W.root+'/common/decisions/Internal Factions.txt',encoding='utf-8-sig',errors='replace').read())+[(k,o,[x for x in b if x[0]=='MD_hearts_and_minds_campaign']) for k,o,b in parse(open(W.root+'/common/decisions/protests.txt',encoding='utf-8-sig',errors='replace').read()) if isinstance(b,list)]+([(k,o,[x for x in b if x[0] in('JAP_overcome_the_slump','JAP_cash_transfers_households_decision','JAP_temporary_consumption_tax_cut','JAP_active_public_investment_decision','JAP_stimulating_demand_durable_goods_decision','JAP_wage_negotiations')]) for k,o,b in parse(open(W.root+'/common/decisions/05_japan.txt',encoding='utf-8-sig',errors='replace').read()) if isinstance(b,list)]):
                for n,_,x in b if isinstance(b,list) else ():
                    if not isinstance(x,list):continue
                    d={a:z for a,_,z in x}
                    if 'activation' in d:continue
                    World.FACDEC[n]=dict(cost=float(d.get('cost',0)),days=float(d.get('days_remove',0)),wait=float(d.get('days_re_enable',0)),mod={a:float(z) for a,_,z in d.get('modifier',[])},start=d.get('complete_effect',[]),end=d.get('remove_effect',[]),visible=d.get('visible',[]),available=d.get('available',[]))
        for n,d in World.FACDEC.items():
            if 'fds_'+n not in W.E:W.E['fds_'+n]=(d['start'],{});W.E['fde_'+n]=(d['end'],{})
        return World.FACDEC
    NATDEC={}
    def natdec(W,n):
        """any other decision without a target, straight from Millennium Dawn's files: price, duration, modifiers, start and end effect"""
        k=(W.root,n)
        if k not in World.NATDEC:
            import aidec
            d=aidec.load(W.root)[0].get(n)
            if d is None:World.NATDEC[k]=None
            else:
                C=d['_C'];K={**W.consts,**C};L=lambda b:b if isinstance(b,list) else [];cat=aidec.load(W.root)[1].get(d['_cat'],{})
                num=lambda q:float(C[q[1:]]) if isinstance(q,str) and q.startswith('@') and q[1:] in C else float(q) if isinstance(q,str) and isnum(q) else 0.0
                World.NATDEC[k]=dict(cost=num(d.get('cost','0')),days=num(d.get('days_remove','0')),wait=num(d.get('days_re_enable','0')),once=d.get('fire_only_once')=='yes',raw=[(a,z) for a,_,z in L(d.get('modifier')) if isinstance(z,str)],C=C,
                    start=L(d.get('complete_effect')),end=L(d.get('remove_effect')),visible=L(cat.get('visible'))+L(d.get('visible')),available=L(cat.get('available'))+L(d.get('available'))+L(d.get('custom_cost_trigger')))
        d=World.NATDEC[k]
        if d and 'fds_'+n not in W.E:
            W.E['fds_'+n]=(d['start'],d['C']);W.E['fde_'+n]=(d['end'],d['C'])
        return d
    def decof(W,n):
        q=W.facdecs()
        if n in q:return q[n]
        if n not in W.natl:
            d=W.natdec(n);K={**W.consts,**d['C']};W.natl[n]=dict(d,mod={a:(float(z) if isnum(z) else W.val(z,K)) for a,z in d['raw']})
        return W.natl[n]
    facn=None
    def facdecide(W,s,n):
        d=W.decof(n)
        if W.facn is None:W.facn=collections.Counter();W.facwait={}
        K={**W.consts,**d.get('C',{})}
        if not W.trig(d['visible'],K)(Fr(s)) or not W.trig(d['available'],K)(Fr(s)):W.warn['decision not visible: '+n]+=1
        if d.get('once') and n in s.ex.setdefault('decdone',set()):W.warn['decision done twice: '+n]+=1
        s.ex.setdefault('decdone',set()).add(n)
        if W.facwait.get((id(s),n),0)>W.day:W.warn['decision still waiting: '+n]+=1
        W.facwait[id(s),n]=W.day+d['days']+d['wait'];W.facn[n]+=1
        W.run('fds_'+n,s)
        if d['days']:s.ex['decisions'].add(n);s.ex.setdefault('decmod',[]).append(n);W.decq.append((W.day+d['days'] if d['days']>0 else 1e9,s,n));W.mdirty=True
        else:W.run('fde_'+n,s)
    def facend(W,s,n):
        if n in s.ex.get('decmod',()):s.ex['decmod'].remove(n)
        W.mdirty=True;W.tmp.clear();W.run('fde_'+n,s)
    # ---- foreign investors (99_AI_investment_scripted_effects.txt, 99_investment_scripted_effects.txt)
    INV=None;TOPSHARE=None
    REG=None
    def REGION(W):
        if World.REG is None:World.REG={t:('sa' if t in 'ARG BOL BRA CHL COL ECU GUY PRU PAR SUR URG VEN'.split() else 'na') if x[1]=='am' else 'oc' if t in('AST','NZL','PAP') else x[1] for t,x in json.load(open(SP+'gdp0.json')).items()}
        return World.REG
    DYN=None
    def offerrate(W):
        """offers a year for this country as it is now (invdyn.py): rich, highly taxed, corrupt or indebted countries get fewer"""
        if World.DYN is None:World.DYN=json.load(open(SP+'invdyn.json'))
        me=W.main;v=me.v;I=me.ex['ideas'];c=next((i[-2:] for i in I if i.startswith('corruption_level_')),'05');n=v.get('interest_rate',0);tax=v.get('corporate_tax_rate',25)
        s=60-2*v.get('gdp_per_capita',10)-(tax*.5 if tax>30 else 0)-min(20,.002*v['gdp_total'])-{'10':25,'09':20,'08':17.5,'07':15,'06':12.5,'05':10,'04':7.5,'03':5,'02':2,'01':0}.get(c,10)
        s-=60*('non_state_actor' in I or 'lacks_international_recognition' in I);s+=30*(W.availciv(me)<15)
        s+=-500 if n>9.999 else -40 if v.get('treasury_rate',0)<-3 else -20 if n>7.999 else 0
        s+=-30 if 'depression' in I else -15 if 'recession' in I else 10 if('fast_growth' in I or 'economic_boom' in I) else 5 if 'stable_growth' in I else 0
        def f(c):
            if s<=c[0][0]:return c[0][1]
            for (a,b),(d,e) in zip(c,c[1:]):
                if s<=d:return b+(e-b)*(s-a)/max(d-a,1e-9)
            return c[-1][1]
        y=2000+W.day/365;C=W.DYN['curve'];Y=sorted(C,key=int);lo=max([q for q in Y if int(q)<=y],default=Y[0],key=int);hi=min([q for q in Y if int(q)>=y],default=Y[-1],key=int)
        w=0 if lo==hi else (y-int(lo))/(int(hi)-int(lo));return (f(C[lo])*(1-w)+f(C[hi])*w)*W.DYN['k'].get(me.ex['origtag'],1.0)
    def offers2(W):
        import fdimodel
        me=W.main;v=me.v
        for p in [p for p in W.fdi if p[0]<=W.day]:
            W.fdi.remove(p)
            if p[1] in me.ex['states'] and W.free(p[1],p[2])>0:
                p[1].ex['b'][p[2]]+=1;W.fdin[p[2]]+=1;W.mdirty=True
                if p[3] is not None:W.opadd(me,p[3],'investments_construction_opinion')
            else:W.fdin['lost']+=1
        for i,b,x,n,price in W.fdx.week():
            c=W.tags.get(i);W.fdin['accepted']+=1;W.fdin['from '+i]+=1;v['treasury']-=.1*price;W.fdi.append((W.day+max(1,round(n)),x,fdimodel.BLD[b],c))
            
            if W.day>=W.infgain.get(i,-99)+14:       # default game rules: 1.5 % influence for the investor, at most once in 14 days
                W.infgain[i]=W.day;W.tmp.clear();W.tmp.update(percent_change=1.5,tag_index=float(c.id),influence_target=float(me.id));W.run('change_influence_percentage',me);W.tmp.clear()
        for i in W.fdx.inv:W.lendermoney(i)                 # the scripts may ask how rich the investors are
        for i in W.infl:
            if i not in W.fdx.inv:W.lendermoney(i)
        for i in W.fdx.inv:
            c=W.tags.get(i)
            if c is not None:c.v['active_projects']=float(len(W.fdx.act[i]))
    def offers(W):
        me=W.main;v=me.v
        if W.R.get('fdi2') and W.fdx is not None:return W.offers2()
        if World.INV is None:World.INV=json.load(open(SP+'invrate.json'))
        if 'invr' not in W.__dict__:W.invr=random.Random(W.rng.random());W.fdi=[];W.fdin=collections.Counter()
        for p in [p for p in W.fdi if p[0]<=W.day]:
            W.fdi.remove(p)
            if p[1] in me.ex['states'] and W.free(p[1],p[2])>0:p[1].ex['b'][p[2]]+=1;W.fdin[p[2]]+=1;W.mdirty=True
            else:W.fdin['lost']+=1
        if W.invr.random()>=W.R['offers']*(W.offerrate() if W.R.get('invdyn') else W.INV.get(me.ex['origtag'],1.0))/52.143:return
        W.fdin['offers']+=1
        if not W.flag(me,'int_auto_accept_investment_flag'):return
        pop=sum(x.ex['pop'] for x in me.ex['states'])/1e6;un=v.get('total_unemployed_percentage_display',.05);tax=v.get('corporate_tax_rate',25);av=W.availciv(me);gc=v.get('gdp_per_capita',10);L=[]
        poor=-100 if un<(.02 if pop<30 else .01) else 0
        for x in me.ex['states']:
            q=x.ex['pop']/1000;adj=-(20*(q<100)+40*(q<85)+80*(q<60))+(20 if W.flag(x,'currently_encouraged_investments') else 0);P=[a[2] for a in W.fdi if a[1] is x];sh=-15 if any(a!='infrastructure' for a in P) else 0;b=x.ex['b']
            def add(n,z):
                if W.free(x,n)>0:L.append((z+adj+W.invr.uniform(-15,15),n,x))
            add('industrial_complex',170-25*b.get('industrial_complex',0)-40*P.count('industrial_complex')-(5 if av>15 else 0)-(10 if av>30 else 0)-(15 if av>45 else 0)+poor+sh)
            add('offices',180+(10 if tax>22 else 0)+(15 if tax>27 else 0)+(20 if tax>32 else 0)-25*b.get('offices',0)-40*P.count('offices')-(15 if av<1 else 0)-(12 if av<5 else 0)-(8 if av<10 else 0)-(5 if av<15 else 0)-(15 if gc<15 else 0)+poor+sh)
            if b.get('infrastructure',0)+P.count('infrastructure')<5:add('infrastructure',175-20*b.get('infrastructure',0)-15*sum(W.free(x,'industrial_complex')<k for k in(2,5,10)))
        if not L:return
        z,n,x=max(L,key=lambda q:q[0])
        if z<=100:W.fdin['nothing to build']+=1;return
        i={'industrial_complex':1,'infrastructure':4,'offices':5}[n];price=W.G.arr['build_cost_array'][i]*max(.1,1+W.mod(me,'receiving_investment_cost_modifier'))
        days=W.cost(x,n)/(75*max(.2,1+.15*x.ex['b'].get('infrastructure',0)+.05*x.ex['b'].get('internet_station',0)-W.mod(me,'receiving_investment_duration_modifier')))
        W.fdin['accepted']+=1;v['treasury']-=.1*price;W.fdi.append((W.day+max(1,round(days)),x,n))
        # the investor gains one point of influence, everybody else shrinks to make room
        A=me.arr.setdefault('influence_array_val',[]);T=me.arr.setdefault('influence_array',[])
        if A:
            k=W.invr.randrange(min(3,len(A)));A[k]+=1;o=v.get('domestic_influence_amount',100.0)+sum(A)-A[k];f=(100-A[k])/o if o>0 else 1
            v['domestic_influence_amount']=v.get('domestic_influence_amount',100.0)*f
            for j in range(len(A)):
                if j!=k:A[j]*=f
            while k>0 and A[k]>A[k-1]:A[k],A[k-1]=A[k-1],A[k];T[k],T[k-1]=T[k-1],T[k];k-=1
        else:A.append(1.0);T.append(0.0);v['domestic_influence_amount']=99.0
    # ---- United Nations (budget of the aid programs per week, number of receivers and the limits, all from worldsnap2.py; income of the world grows WORLDG a year)
    UNB=dict(esco=(4.56,18),ido=(6.10,22),cdf=(14.30,126));UNP=dict(esco=.01,ido=.015,cdf=.025);UNLIM=dict(speed=1.32,research=.267,civ=16.0,prod=960.7);unno=()
    def unshare(W,k):
        b,n=W.UNB[k];return b*(1+W.R['wgdp'])**(W.day/365)/(n+(W.main.tag not in W.unhad.get(k,()) and W.flag(W.main,f'is_getting_{k}_subsidies')))
    unhad={}
    def unpay(W):
        """calculate_united_nations_base_budget and calculate_base_program_contributions for the own country: new amounts every January and when it joins or leaves"""
        me=W.main;v=me.v
        if 'united_nations_member' not in me.ex['dyn']:return
        v['united_nations_base_expenses']=v['gdp_total']*W.G.v.get('general_operating_budget_contribute_percent',.0001)/52;v['united_nations_old_aid_expenses']=-1.0
        v['united_nations_contribution_percent']=v['united_nations_base_expenses']/.161
        for k in W.UNP:me.flags['update_'+k]=(1.0,1e9)
        W.tmp.clear();W.run('calculate_base_program_contributions',me)
    def unweek(W):
        """calculate_un_program_budgets, every week"""
        me=W.main;v=me.v;M=me.ex['dyn']
        if 'united_nations_member' not in M:return
        W.tmp.clear();W.run('update_optional_contributions',me)
        tot=sum(W.UNB[k][0] for k in W.UNB)*(1+W.R['wgdp'])**(W.day/365);g=lambda k:W.flag(me,f'is_getting_{k}_subsidies')
        sp=W.mod(me,'production_speed_buildings_factor')-v.get('un_ido_construction_speed_var',0);rs=W.mod(me,'research_speed_factor')-v.get('un_esco_research_speed_var',0);civ=v.get('industrial_complex_total',W.lvl(me,'industrial_complex'))-v.get('un_ido_old_building_count',0);L=W.UNLIM
        if g('esco') and (rs>L['research'] or W.ppday(me)>6.999):W.tmp.clear();W.run('revoke_un_esco_subsidies',me);W.unlost.append((W.day,'esco'))
        if g('ido') and (sp>L['speed'] or civ>L['civ']):W.tmp.clear();W.run('revoke_un_ido_subsidies',me);W.unlost.append((W.day,'ido'))
        if g('cdf') and (v['gdp_total']>1000 or v['overall_productivity']>L['prod']+W.G.v['average_world_productivity']-672.8):W.tmp.clear();W.run('revoke_un_cdf_subsidies',me);W.unlost.append((W.day,'cdf'))
        c=lambda x:min(.3,max(0.0,x))
        if g('esco'):x=W.unshare('esco');v['un_esco_political_power_var']=x*.25*.2;v['un_esco_research_speed_var']=c(x*.75*.2)
        if g('ido'):
            x=W.unshare('ido');v['un_ido_construction_speed_var']=c(x*.25*.2);v['un_ido_investment_speed_var']=-v['un_ido_construction_speed_var'];n=float(math.floor(x*.75/.14+.5));v['un_ido_current_building_count']=n;d=n-v.get('un_ido_old_building_count',0.0)
            if d:me.ex['off']['industrial_complex']+=int(d);v['un_ido_old_building_count']=n;W.mdirty=True
        if g('cdf'):x=W.unshare('cdf');v['un_cdf_productivity_var']=c(x*.45*.2);v['un_cdf_construction_cost_var']=-x*.55*.2
        if any(g(k) for k in W.UNB):M.setdefault('un_aid_subsidies_modifier',None)
        v['united_nations_aid_program_contribution_percent']=v.get('united_nations_aid_expenses',0)/tot;q=v['united_nations_aid_program_contribution_percent']*(1-.2*sum(g(k) for k in W.UNB));z=-2*sum(W.unshare(k) for k in W.UNB if g(k))/tot
        v['united_nations_political_power_var']=.5*q;v['united_nations_influence_gain_var']=v['united_nations_influence_defense_var']=v.get('united_nations_contribution_percent',0.0)+q+z;v['united_nations_investment_duration_var']=v['united_nations_investment_cost_var']=-.5*(v.get('united_nations_contribution_percent',0.0)+q)
    def january(W):
        """what on_monthly does once a year"""
        me=W.main
        for n in('state_init_setup','EDU_annual_pulse_for_learning_stuff'):
            if n in W.E:
                W.tmp.clear();W.run(n,me)
        if me.v.get('printing_money_var',0)>0:me.v['printing_money_var']-=1
        if W.R['un']:W.unpay()
    RANK=None;RANKN={'eu':7,'af':3,'me':3,'as':7,'am':4};RANKED=('super_power','great_power','large_power','regional_power','minor_power','non_power');useworld=True
    def rank(W):
        """MD's Power Status: share of the world's GDP times own influence; the other countries grow WORLDG a year"""
        me=W.main
        if not W.useworld:return
        if World.RANK is None:World.RANK=json.load(open(SP+'gdp0.json'))
        R=World.RANK;t=me.name;k=(1+W.R['wgdp'])**(W.day/365);reg=R.get(t,[0,''])[1]
        x=me.v['gdp_total']*me.v.get('domestic_influence_amount',50)/100
        sh=x/(sum(a for n,(a,_) in R.items() if n!=t)*k+x)
        top=sum(1 for n,(a,r) in R.items() if r==reg and n!=t and a*k>x)<W.RANKN.get(reg,0)
        i='non_power' if sh<.002 else 'super_power' if sh>.15 else 'great_power' if sh>.065 else 'large_power' if sh>.025 else 'regional_power' if top else 'minor_power'
        me.ex['share']=sh
        if i not in me.ex['ideas']:
            for x in W.RANKED:
                if x in me.ex['ideas']:W.remidea(me,x)
            W.addidea(me,i);W.mdirty=True
    def renew(W):
        for s in W.main.ex['states']:
            s.v['renewable_energy_random_var']=W.R['renew']
        if 'random_renewable_variable_calculation' in W.E:
            try:W.run('random_renewable_variable_calculation',W.main)
            except Exception as e:W.warn['renew '+str(e)[:60]]+=1
    # ---- trade (assumption: world buys a fixed part of what the trade law offers)
    DEMAND=0.6
    def exported(W,s,r):
        if s is None:return 0.0
        o=W.produced(s,r)*min(1,max(0,W.mod(s,'min_export')))
        return o if W.R['lawexport'] else o*W.DEMAND+s.ex.get('sold',{}).get(r,0.0)
    # world trade: part of the offered amount that somebody buys, per resource (from worldsnap.py)
    RATIO=dict(oil=.43,steel=.2,aluminium=.09,tungsten=.17,chromium=.13,rubber=.08,microchips=.55,composites=.01);UNIT=dict(microchips=6,composites=6)
    PRICES=dict(oil=(7.2,1.36,38),steel=(.04,.005,.12),aluminium=(.26,.042,1.05),tungsten=(.28,.056,1.4),chromium=(.18,.036,.9),rubber=(.09,.018,.45),microchips=(2.5,1.58,40),composites=(2.1,1.42,35))
    def sold(W,s,r):
        """what other countries buy of the offered amount"""
        o=W.produced(s,r)*min(1,max(0,W.mod(s,'min_export')))
        return min(o,o*(min(1,W.RATIO[r]*W.R['ratio']) if W.R['lawexport'] else W.DEMAND)+s.ex.get('sold',{}).get(r,0.0))
    def market(W):
        """recalculate_resources_price: every month for the whole world"""
        for r,(p,a,b) in W.PRICES.items():W.G.v[{'microchips':'microchip','composites':'composite'}.get(r,r)+'_price']=min(b,max(a,p*2*W.RATIO[r]*W.R['ratio']))
    def gotciv(W,s):
        """factories of the buyers"""
        return sum(W.sold(s,r)/W.UNIT.get(r,8) for r in W.RATIO) if W.R['exportciv'] else 0.0
    def consumed(W,s,r):
        t=W.lvl(s,'microchip_plant')*{'tungsten':3,'chromium':2}.get(r,0)+W.lvl(s,'composite_plant')*{'rubber':1,'chromium':1,'oil':1}.get(r,0)
        if r in('microchips','composites'):t+=max(0,W.mod(s,'country_resource_cost_'+r))
        return t
    AUTOIMPORT=True   # the player buys what the factories need by hand
    def imported(W,s,r):
        if s is None:return 0.0
        t=s.ex.get('imp',{}).get(r,0.0)
        if r in('microchips','composites') or not W.AUTOIMPORT:return t
        need=W.consumed(s,r)+(W.OILWANT(s) if r=='oil' else 0)
        return max(t,need-(W.produced(s,r)-W.exported(s,r)),0.0)
    HANDOIL=False
    def OILWANT(W,s):
        if not W.HANDOIL:return 0.0
        return max(0.0,-(W.mod(s,'base_fuel_gain')+W.mod(s,'fuel_gain_from_states')*max(0,1+W.mod(s,'fuel_gain_factor_from_states'))))/(16*max(.1,1+W.mod(s,'fuel_gain_factor')))
    def balance(W,s,r):
        if s is None:return 0.0
        return W.produced(s,r)-W.exported(s,r)-W.consumed(s,r)+W.imported(s,r)
    def availciv(W,s):
        n=W.lvl(s,'industrial_complex');n+=math.floor(W.gotciv(s)+1e-6)-math.floor(n*s.ex.get('cicto',0)+1e-6);cg=max(0.0,min(1.0,W.mod(s,'consumer_goods_expected_value')*(W.product(s,'consumer_goods_factor') if W.R['cgmult'] else 1+W.mod(s,'consumer_goods_factor'))))
        imp=sum(W.imported(s,r) for r in('tungsten','chromium','rubber','oil'))/8
        return max(0.0,n-math.floor(cg*(n+W.lvl(s,'arms_factory'))+1e-6)-math.ceil(imp))
    def product(W,s,name):
        """(1+a)(1+b)... over everything that changes the number"""
        k='*'+name;c=s.ex['cache'];W.mod(s,name);c=s.ex['cache']
        if k not in c:
            p=1.0
            for i in sorted(s.ex['ideas']):p*=1+W.D.ideas.get(i,{}).get(name,0.0)
            for i in sorted(s.ex['techs']):
                x=W.D.techs.get(i)
                if x:p*=1+x['mod'].get(name,0.0)
            p*=1+s.ex.get('extra',{}).get(name,0.0);c[k]=p
        p=c[k]
        for m in s.ex['dyn']:
            for a,z in W.D.dyn.get(m,((),{}))[0]:
                if a==name:p*=1+(float(z) if isnum(z) else W.dynval(s,z))
        return max(0.0,p*(1+W.stabmod(s,name)))
    # ---- army
    def men(W,s):
        """all soldiers: in the units and in the reserve the conscription law allows"""
        p=sum(x.ex['pop'] for x in s.ex['states'])
        if not W.R['army']:return p*.02
        return max(s.ex['army']['mp'][0] if s.ex.get('army') else 0.0,p*max(0.0,W.mod(s,'conscription'))*max(0.0,1+W.mod(s,'conscription_factor')))
    def muster(W,s):
        import army
        U=army.units(W.root);A=U.new()
        for n in s.ex.get('oob',{}).values():U.oob(n,A)
        for x in s.ex.get('gear',()):U.stock(x,A)
        U.settle(A);A.pop('tpl');s.ex['army']=A
    # ---- fuel (hourly gain, stock with a cap)
    def fuelcap(W,s):return 750000+W.mod(s,'max_fuel_building')*1000*(1+W.mod(s,'max_fuel_factor'))
    def fueladd(W,s,x):s.ex['fuel']=max(0.0,min(W.fuelcap(s),s.ex['fuel']+x))
    def fuelhour(W,s):
        oil=max(0.0,W.balance(s,'oil'))
        idle=.05*1.5*sum(s.ex['army']['bat'].values()) if W.R['idlefuel'] and s.ex.get('army') else 0.0
        return 0.1-idle+W.mod(s,'base_fuel_gain')+(16*oil)*max(0,1+W.mod(s,'fuel_gain_factor'))+W.mod(s,'fuel_gain_from_states')*max(0,1+W.mod(s,'fuel_gain_factor_from_states'))
    # ---- time
    PPBASE=2.0
    def ppday(W,s):return (W.PPBASE+W.R['pp']+W.mod(s,'political_power_gain'))*max(0,1+W.mod(s,'political_power_factor'))
    def infrab(W):
        if W._ib is None:
            W._ib=set()
            for f in glob.glob(W.root+'/common/buildings/*.txt'):
                for k,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
                    if k=='buildings':W._ib|={n for n,_,x in b if isinstance(x,list) and any(a=='infrastructure_construction_effect' and z=='yes' for a,_,z in x)}
        return W._ib
    _ib=None
    def speed(W,s,b):
        o=s.ex['owner']
        x=1+W.mod(o,'production_speed_buildings_factor')+W.mod(o,f'production_speed_{b}_factor')+W.mod(s,'state_production_speed_buildings_factor')+W.mod(s,f'state_production_speed_{b}_factor')
        infra=1+0.75*s.ex['b'].get('infrastructure',0)/6 if (b in W.infrab() if W.R['infraflag'] else b!='infrastructure') else 1
        return max(0.05,x)*infra
    def cost(W,s,b):
        x=W.D.bld[b];n=s.ex['b'].get(b,0);return x['cost']+x['extra']*n
    def construct(W,days=1):
        me=W.main;av=W.availciv(me);left=av*1.0;W.idle+=0
        for it in W.queue:
            if left<=0:break
            n=min(15,left);left-=n;it[2]+=n*W.R['base']*W.speed(it[0],it[1])*days
        W.idleciv+=left*days;W.totciv+=av*days
        for it in [i for i in W.queue if i[2]>=W.cost(i[0],i[1])]:
            W.queue.remove(it);it[0].ex['q'].remove(it[1]);it[0].ex['b'][it[1]]+=1;W.built[it[1]]+=1;W.mdirty=True
    idle=0;idleciv=0.0;totciv=1e-9
    WEEKLY=('worker_requirements_variable_gdpc_converging','microchip_update','composite_update','update_tension_premium','ingame_update_setup')
    def weekly_core(W):
        me=W.main;v=me.v
        for n in W.WEEKLY:
            if n in W.E:W.tmp.clear();W.run(n,me)
        W.tmp.clear();W.run('calculate_energy_use',me)
        if W.flag(me,'automation_energy_consumption_policy') and 'automation_energy_consumption_policy_weekly' in W.E:W.run('automation_energy_consumption_policy_weekly',me)
        W.tmp.clear();W.run('nuclear_reactor_fuel_consumption',me)
        for c in W.sell:
            d=c.v['total_nuclear_reactor_fuel_production']-c.v['nuclear_fuel_consumption'];c.v['var_reactor_material_stockpile']=max(0.0,c.v['var_reactor_material_stockpile']+d*(W.SELLSHARE if d>0 else 1))
    def flag(W,s,f):
        x=s.flags.get(f);return x is not None and x[1]>W.day
    AUTO=('automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_crime_fighting','automation_budget_education_budget','automation_budget_health_budget','automation_budget_social_budget','automation_budget_military_spending')
    def weekly_post(W):
        me=W.main;v=me.v
        def taxes():
            if any(W.flag(me,x) for x in W.AUTO):W.tmp.clear();W.reason='md auto';W.run('automation_economy_weekly',me);W.reason=''
        def builds():
            if W.flag(me,'automation_internal_investments') and W.flag(me,'automation_internal_investment_upkeep_paid'):W.tmp.clear();W.run('automation_internal_investments_weekly',me)
        for q in((builds,taxes) if W.R['clock'] else (taxes,builds)):q()
        v['int_investments']=v.get('int_investments',0)+v.get('int_investments_reinvest_rate',0)
        v['treasury']=v.get('treasury',0)+v.get('treasury_rate',0)
        W.tmp.clear();W.run('automated_debt_taker',me)
    MONTHLY=('civilian_microchip_consumption','AGRI_plow_the_fields','monthly_tick_internal_factions_opinion','calculate_expected_spending','recalculate_law_desires','apply_protest_effects','productivity_growth_effect','calculate_currency_strength','calculate_unrest_growth')
    MONTHLY2=('recalculate_party','gov_pop_calculation','update_neighbors_effects','civilian_microchip_consumption','AGRI_plow_the_fields','monthly_tick_internal_factions_opinion','calculate_expected_spending','recalculate_law_desires','apply_protest_effects','calculate_unrest_growth','random_protest_events','months_open','productivity_growth_effect','calculate_currency_strength')
    def months_open(W):
        v=W.main.v;v['months_at_open_borders']=min(1.36,max(1.0,v.get('months_at_open_borders',0.0)+.03)) if 'open_borders' in W.main.ex['ideas'] else 1.0
    def monthly_core(W):
        if W.year+W.day/365>2009.003:W.G.v['bitcoin_reserve_income']=random.Random(W.day).uniform(.15,.65)
        me=W.main;W.renew()
        if W.R['clock'] and W.G.v['month']==1 and W.day>30:W.january()
        for n in(W.MONTHLY2 if W.R['clock'] else W.MONTHLY):
            if n=='months_open':W.months_open()
            elif n in W.E and n not in W.nomonth:
                W.tmp.clear()
                try:W.run(n,me)
                except Exception as e:W.warn[f'{n}: {type(e).__name__} {str(e)[:80]}']+=1;W.nomonth.add(n) if W.warn[f'{n}: {type(e).__name__} {str(e)[:80]}']>3 else None
        if 'child_soldiers' in me.ex['ideas'] and me.v.get('child_soldiers_recruitment'):me.v['child_soldiers']=max(0.0,me.v.get('child_soldiers',0.0)+me.v['child_soldiers_recruitment'])
        if W.R.get('fdi2'):                 # default game rule: own influence grows by .05 % a month
            W.tmp.clear();W.tmp['percent_change']=(.05+W.mod(me,'foreign_influence_monthly_domestic_independence_gain_modifier'))*(1+W.mod(me,'foreign_influence_monthly_domestic_independence_gain_factor'));W.run('change_domestic_influence_percentage',me);W.tmp.clear()
        # population
        g=0.0005*max(W.R['popfloor'],1+W.mod(me,'monthly_population'))
        for s in me.ex['states']:s.ex['pop']*=1+g
        # world average productivity: slow outside trend
        if W.R['wstart'] and W.G.v['average_world_productivity']<W.R['wstart']:W.G.v['average_world_productivity']=W.R['wstart']
        W.G.v['average_world_productivity']+=W.R['wprod'];W.G.v['productivity_center']=max(1000,W.G.v['average_world_productivity'])
        W.G.v['cumulative_world_productivity']=W.G.v['world_population']=0.0
    nomonth=set()
    def techs_on_time(W,lag=0,files=('industry.txt','engineering.txt')):
        """every economy technology is known in the year it is dated"""
        y=W.year+(W.day/365)-lag;me=W.main
        for n,x in W.D.techs.items():
            if x['file'] in files and x['year']<=y and n not in me.ex['techs']:W.learn(me,n)
    ORDER=None
    def order(W):
        """research order: value per cost (techvalue.json, measured with techval.py); without the file the cheap productivity technologies come first"""
        if World.ORDER is None:
            try:World.ORDER=json.load(open(SP+'techvalue.json'))
            except Exception:World.ORDER={}
        V=World.ORDER;w=dict(productivity_growth_modifier=1.0,research_speed_factor=1.5,production_speed_buildings_factor=1.2,renewable_energy_gain_multiplier=.05,energy_use_multiplier=-1.0,monthly_population=.3,agricolture_productivity_modifier=.3)
        def v(n):
            if n in V:return V[n]
            x=W.D.techs[n];return sum(w.get(a,0)*z for a,z in x['mod'].items())/x['cost']
        return v
    ECOF=('industry.txt','engineering.txt')
    def parents(W):
        if W._pa is None:
            W._pa=collections.defaultdict(set)
            for n,x in W.D.techs.items():
                for q in x['paths']:W._pa[q].add(n)
        return W._pa
    _pa=None
    def lab(W):
        """research slots: 250 days x cost / speed; every year ahead of its date makes a technology 100 % slower"""
        me=W.main;L=me.ex.setdefault('lab',[]);y=W.year+W.day/365;sp=max(.01,1+W.mod(me,'research_speed_factor'))
        for x in L:x[1]-=sp/(1+max(0.0,W.D.techs[x[0]]['year']-y))
        for x in [x for x in L if x[1]<=0]:L.remove(x);W.learn(me,x[0]);W.nres=W.nres+1
        if W.ADV and len(L)<me.ex['slots'] and W.day>=me.ex.get('labwait',0) and me.v.get('MDAE_version'):W.advised(me,L)
        elif len(L)<me.ex['slots'] and W.day>=me.ex.get('labwait',0):
            P=W.parents();v=W.order();busy={x[0] for x in L};T=me.ex['techs'];C=[]
            for n,x in W.D.techs.items():
                if x['file'] not in W.ECOF or n in T or n in busy or x['year']>y+.5:continue
                if n in W.XOR and (W.XOR[n] in T or W.XOR[n] in busy):continue
                p=P.get(n)
                if p and not any(q in T for q in p):continue
                if x['allow'] and not W.techok(n):continue
                C.append((v(n)/(1+max(0.0,x['year']-y)),n))
            C.sort(reverse=True)
            while len(L)<me.ex['slots'] and C:
                n=C.pop(0)[1];L.append([n,250.0*W.D.techs[n]['cost']])
            if len(L)<me.ex['slots']:me.ex['labwait']=W.day+30
    nres=0
    XOR={'lte':'wimax','wimax':'lte'}   # Millennium Dawn: only one of the two
    ADV=False   # True: the player researches what the panel of the mod says
    ADVN={}
    def advised(W,me,L):
        if W.modroot not in World.ADVN:
            t=open(W.modroot+'/common/scripted_localisation/MDAE_scripted_localisation.txt').read();i=t.index('name = MDAE_GetTech1\n');t=t[i:t.index('defined_text',i)]
            World.ADVN[W.modroot]={int(a):b.replace('MDAE_name_','') for a,b in re.findall(r'MDAE_tech1 = (\d+) \} \}\s*localization_key = (\w+)',t)}
        N=World.ADVN[W.modroot];q=(W.reason,W.root_scope)
        if 'fuel_efficiency2' not in W.D.techs:   # Millennium Dawn 2.1 has other names for some technologies
            import vers;N={k:n if n in W.D.techs else vers.TECH.get(n,n) for k,n in N.items()}
        while len(L)<me.ex['slots']:
            W.tmp.clear();W.root_scope=me;W.reason='mod';W.run('MDAE_research',me);n=N.get(int(me.v.get('MDAE_tech1',0)))
            if not n or n in me.ex['techs'] or any(x[0]==n for x in L):
                if n:W.warn['advice names '+n+' again']+=1
                me.ex['labwait']=W.day+7;break
            L.append([n,250.0*W.D.techs[n]['cost']])
        W.reason,W.root_scope=q
    def techok(W,n):
        k='allow '+n
        if k not in W.cE:W.cE[k]=[W.trig(z,{**W.consts,**c}) for z,c in W.D.techs[n]['allow']]
        try:return all(t(Fr(W.main)) for t in W.cE[k])
        except Exception as e:W.warn['tech allow '+n+' '+str(e)[:40]]+=1;return False
    def day1(W):
        me=W.main;W.day+=1;me.ex['pp']=min(2500,me.ex['pp']+W.ppday(me))
        for i,d in list(me.ex['timed'].items()):
            if d<=W.day:W.remidea(me,i);me.ex['timed'].pop(i)
        for q in [q for q in W.decq if q[0]<=W.day]:
            W.decq.remove(q);q[1].ex['decisions'].discard(q[2])
            if q[2] in W.facdecs() or W.natdec(q[2]):W.facend(q[1],q[2]);continue
            if q[2] in('gdp_gain_slot','gdp_c_gain_slot'):
                if W.R['clock']:W.tmp.clear();W.run('dec_'+q[2],q[1]);continue
                n='next_slot_from_gdp'+('_c' if '_c_' in q[2] else '');q[1].v[n]=q[1].v.get(n,1)+1;q[1].ex['slots']+=1
                if q[2]=='gdp_gain_slot':q[1].v['treasury']-=.004*q[1].v['gdp_total']
        for s in [me]+me.ex['states']:
            for m,d in list(s.ex['dyn'].items()):
                if d is not None and d<=W.day:
                    s.ex['dyn'].pop(m)
                    if s.kind=='s':W.mdirty=True
        W.protests(me);W.bankruptcy(me);W.fuelorder(me)
        if W.day==540:
            for i in('BRA_idea_crippled_currency_one','BRA_idea_crippled_currency_two','TUR_no_economic_plan','EGY_broken_economy_idea','IND_rupiah_crisis','IND_asian_crisis'):W.remidea(me,i)   # the player does this national focus
        W.fueladd(me,24*W.fuelhour(me));me.ex['ndry']=me.ex.get('ndry',0)+(me.ex['fuel']<=0)
        if W.R['slots']:W.lab()
        if W.R['clock'] and (W.flag(me,'automation_combat_foreign_influence') or W.flag(me,'automation_attack_foreign_influencers')):W.tmp.clear();W.root_scope=me;W.reason='influence';W.run('automation_influence_daily',me);W.reason=''
        if 'energy_on_daily' in W.E:W.tmp.clear();W.root_scope=me;W.run('energy_on_daily',me)
        W.construct()
    foday=None
    def fuelorder(W,me):
        """Millennium Dawn's mission 'energy_automatic_fuel_purchase': every 28 days 100k fuel when the tanks are below 20%, also while a financial collapse is announced"""
        if 'energy_automatic_fuel_purchase' not in me.ex['missions']:W.foday=None;return
        if W.foday is None:W.foday=W.day
        elif W.day-W.foday>=28:
            W.foday=W.day
            if me.ex['fuel']<0.2*W.fuelcap(me):W.tmp.clear();W.run('buy_fuel_from_the_market_effect',me);me.flags['recently_bought_fuel']=(1.0,W.day+28);W.orders=getattr(W,'orders',0)+1
    bkday=None;bkn=None
    def bankruptcy(W,me):
        """the mission 'bankruptcy_incoming_collapse' starts by itself when the interest on the debt is higher than the income; after 360 days the debt is cut"""
        m='bankruptcy_incoming_collapse';mi=me.ex['missions'];bad=me.v.get('debt_rate',0)-me.v.get('potential_income',0)
        if W.bkn is None:W.bkn=collections.Counter()
        if m in mi:
            W.bkn['days']+=1
            if bad<0:mi.discard(m);W.bkday=None;me.ex['pp']=min(2500,me.ex['pp']+150);W.bkn['ended']+=1
            elif W.day-W.bkday>=360:mi.discard(m);W.bkday=None;W.bkn['collapse']+=1;W.tmp.clear();W.run('restructure_debt_after_financial_collapse',me)
        elif bad>0 and not W.flag(me,'recent_financial_collapse'):mi.add(m);W.bkday=W.day;W.bkn['started']+=1
        m='debt_default_main_mission'   # half of the debt of a bankruptcy has to be settled within 360 days
        if m in mi:
            if W.dfday is None:W.dfday=W.day;W.bkn['defaults']+=1
            r='complete_effect' if me.v.get('debt_default_left',0)<1 else 'timeout_effect' if W.day-W.dfday>=360 else None
            if r:
                if 'dfm_'+r not in W.E:
                    q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());d={k:v for x in q for k,_,v in x[2]}[m]
                    W.E['dfm_'+r]=([v for k,_,v in d if k==r][0],{})
                mi.discard(m);W.dfday=None;W.bkn['settled' if r[0]=='c' else 'NOT SETTLED']+=1;W.tmp.clear();W.run('dfm_'+r,me)
    dfday=None
    imfd=None;imday=None;imfn={}
    @property
    def evq(W):return W.__dict__.setdefault('_evq',[])
    pmok=None;zero=0;PROG=('MD_tax_relief_mission','MD_jobs_program_mission','MD_police_funding_mission');TRACEIDEA=False
    @property
    def decok(W):return W.__dict__.setdefault('_decok',{})
    def imfloan(W,f):
        """the decision 'cheap loans from the IMF': its own conditions, its own effect and a wait of a year"""
        n='dec_imf_loan'
        if n not in W.E:
            q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());d={k:v for x in q for k,_,v in x[2]}['bankruptcy_cheap_loans_from_imf']
            W.E[n]=([v for k,_,v in d if k=='complete_effect'][0],{});W.loanok=[W.trig([v for k,_,v in d if k==z][0],W.consts) for z in('visible','available')];W.loanday=-9999
        if not all(z(f) for z in W.loanok) or W.day-W.loanday<365:W.warn['cheap IMF loan not possible']+=1;return
        W.loanday=W.day;keep=dict(W.tmp);W.tmp.clear();W.fx(n)(f);W.tmp.clear();W.tmp.update(keep)
    def imfask(W,f):
        """the bailout decision of the IMF: Millennium Dawn's own effect; its question is answered with 'agree' the next day"""
        n='dec_imf_bailout'
        if n not in W.E:
            q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());d={k:v for x in q for k,_,v in x[2]}['bankruptcy_seek_bailout_from_imf']
            W.E[n]=([v for k,_,v in d if k=='complete_effect'][0],{})
            for k,_,x in parse(open(W.root+'/events/Econ_events.txt',encoding='utf-8-sig').read()):
                i=[v for a,_,v in x if a=='id'] if k=='country_event' else []
                if i and re.match(r'bankruptcy\.1\d\d$',i[0]):
                    W.E['ev_'+i[0]]=([e for e in [v for a,_,v in x if a=='option'][0] if e[0] not in('name','ai_chance')],{});W.evhook[i[0]]=lambda f,i=i[0]:W.evq.append(i)
        if not W.imfn:W.imfn=collections.Counter()
        if n not in W.decok:   # what the game asks of a player: the category is only shown above 10% interest
            q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());d={k:v for x in q for k,_,v in x[2]}['bankruptcy_seek_bailout_from_imf']
            q=parse(open(W.root+'/common/decisions/categories/00_decision_categories.txt',encoding='utf-8-sig').read());e={k:v for k,_,v in q}['bankruptcy_decisions']
            W.decok[n]=[W.trig([v for k,_,v in d if k=='available'][0],W.consts),W.trig([v for k,_,v in e if k=='visible'][0],W.consts)]
        if not all(z(f) for z in W.decok[n]):W.warn['IMF bailout without the right to it']+=1
        W.imfn['bailouts']+=1;keep=dict(W.tmp);W.tmp.clear();W.fx(n)(f);W.tmp.clear();W.tmp.update(keep)
    def protests(W,me):
        while W.evq:
            i=W.evq.pop(0);W.imfn[i]+=1;W.tmp.clear();W.run('ev_'+i,me)
        while W.ansq:
            c,i=W.ansq.pop(0);W.bailanswer(c,i)
        """protest movement (180 days) and revolt (850 days) missions with the game's own end conditions"""
        mi=me.ex['missions'];a='MD_incoming_protest_movement';b='MD_incoming_revolt'
        c='cheap_loan_from_the_imf_mission'
        if c in mi:
            if W.imfd is None:
                q=parse(open(W.root+'/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read());W.imfd={k:v for x in q for k,_,v in x[2]}[c]
                W.imfok=W.trig([v for k,_,v in W.imfd if k=='available'][0],W.consts)
            if W.imday is None:
                if not W.imfn:W.imfn=collections.Counter()
                W.imday=W.day;W.imfn['loans']+=1
            r='complete_effect' if W.imfok(Fr(me)) else 'timeout_effect' if W.day-W.imday>=365 else None
            if r:
                mi.discard(c);W.imday=None;W.imfn['balanced' if r[0]=='c' else 'failed']+=1
                W.E['imf_'+r]=([v for k,_,v in W.imfd if k==r][0],{});W.tmp.clear();W.run('imf_'+r,me)
        for m in W.PROG:
            if m in mi:
                if W.pmok is None:break
                if m not in W.mday:W.mday[m]=W.day;W.prot['programs']+=1
                if m not in W.mok:W.mok[m]=W.trig([v for k,_,v in W.pd[m] if k=='available'][0],W.consts)
                r=None
                if W.mok[m](Fr(me)):r='complete_effect';W.prot['programs ok']+=1
                elif W.day-W.mday[m]>=int([v for k,_,v in W.pd[m] if k=='days_mission_timeout'][0]):r='timeout_effect'
                if r:
                    mi.discard(m);W.mday.pop(m);W.E['prog_'+m+r]=([v for k,_,v in W.pd[m] if k==r][0],{});W.tmp.clear();W.run('prog_'+m+r,me)
        if W.pmok is None:
            t=parse(open(W.root+'/common/decisions/protests.txt',encoding='utf-8-sig').read());d={k:v for k,_,v in t[0][2]};W.pd=d;W.mday={};W.mok={}
            W.pmok=W.trig([v for k,_,v in d[a] if k=='available'][0],W.consts);W.prot=collections.Counter();W.pmday=None;W.rvday=None
        if a in mi:
            if W.pmday is None:W.pmday=W.day;W.prot['movements']+=1
            W.prot['days']+=1
            if W.pmok(Fr(me)):mi.discard(a);W.pmday=None;W.prot['ended']+=1;me.ex['stab']=min(1,me.ex['stab']+.02)
            elif W.day-W.pmday>=180:
                mi.discard(a);W.pmday=None
                if W.R['calm'] is None:mi.add(b);W.rvday=W.day;W.prot['revolts']+=1
                elif W.rebel(30.,50.):mi.add(b);W.rvday=W.day;W.exh=0;W.prot['revolts']+=1
                else:W.quiet();W.prot['no rebel state']+=1   # a country with only its capital state
        elif b in mi:
            W.prot['revolt days']+=1
            if W.__dict__.get('_revq'):W.revfire(me)
            W.zero=W.zero+1 if me.v.get('protest_strength',0)<1 else 0
            if W.zero>=60:mi.discard(b);W.prot['revolt over']+=1;W.zero=0;W.quiet();return
            if W.R['calm'] is not None:
                L=[x for x in me.ex['states'] if 'rv' in x.ex]
                for x in L:q=x.ex['rv'];q[0]=min(100.,q[0]+W.R['calm']*(1-q[0]/100)*(1+W.mod(me,'compliance_growth')));q[1]+=max(-.1,min(.1,35-q[1]))
                if (W.day-W.rvday)%30==29:      # once a month: calm states drop out, and the revolt may spread (random_protest_events)
                    for x in L:
                        if x.ex['rv'][0]>49 and x.ex['rv'][1]<40:x.ex.pop('rv');x.flags.pop(W.rvflag(0),None);x.flags[W.rvflag(1)]=(1.0,1e9)
                    W.exh+=5
                    if W.rng.random()*100<min(75,me.v.get('protest_strength',0)-W.exh):
                        if W.rebel(20.,60.) and W.R['revloss']:
                            x=[x for x in me.ex['states'] if x.ex.get('rv')==[20.,60.]][-1];x.v['productivity_state_var']=max(100.0,x.v.get('productivity_state_var',100.0)-30)
                    if W.R['revloss']:
                        z=W.rng.random()*100
                        if z>=70:W.__dict__.setdefault('_revq',[]).append((W.day+30,('industrial_complex','offices','arms_factory')[min(2,int((z-70)//10))]))
                if not any(x.ex['rv'][0]<50 or x.ex['rv'][1]>39 for x in me.ex['states'] if 'rv' in x.ex):mi.discard(b);W.prot['pacified']+=1;W.quiet();return
            if W.day-W.rvday>=850:
                W.quiet();mi.discard(b);W.prot['civil wars' if me.v.get('protest_strength',0)>=1 else 'revolt over']+=1
    exh=0
    def rvflag(W,k):return ('MD_protests_active@','MD_protests_resolved@')[k]+str(W.main.id)
    def revfire(W,me):
        """protests.104-106: rebels burn down a factory or office: rebuild it for 12.5 billion (offices 15.75) or lose it. The player pays from 500 billion GDP on, as the mark in the window says"""
        for q in [q for q in W._revq if q[0]<=W.day]:
            W._revq.remove(q);b=q[1];L=[x for x in me.ex['states'] if 'rv' in x.ex and x.ex['b'].get(b,0)>=1]
            if not L:continue
            c=15.75 if b=='offices' else 12.5
            if me.v['gdp_total']>=500:me.v['treasury']=me.v.get('treasury',0)-c;W.prot['fires paid']+=1
            else:x=W.rng.choice(L);x.ex['b'][b]-=1;W.mdirty=True;W.prot['fires lost']+=1
    def rebel(W,c,r):
        L=[x for x in W.main.ex['states'] if x is not W.main.ex.get('capital') and 'rv' not in x.ex and W.rvflag(1) not in x.flags]
        if not L:return False
        x=W.rng.choice(L);x.ex['rv']=[c,r];x.flags[W.rvflag(0)]=(1.0,1e9);W.prot['rebel states']+=1;return True
    def quiet(W):
        if W.R['calm'] is None:return
        for x in W.main.ex['states']:
            x.ex.pop('rv',None)
            for k in(0,1):x.flags.pop(W.rvflag(k),None)
        W.main.flags['MD_protest_cooldown']=(1.0,W.day+1000)
    def step_week(W,hook=None):
        for _ in range(7):W.day1()
        y=W.year+W.day//365;W.G.v['year']=float(y)
        W.weekly_core();W.weekly_post()
        if W.R['un'] and W.R['clock']:W.unweek()
        if W.R['invest'] and W.R['clock']:W.offers()
        m=int((W.day%365)//30.42)+1
        if m!=W.G.v['month']:
            W.G.v['month']=float(min(12,m))
            if not W.R['slots']:W.techs_on_time(W.techlag)
            if W.R['market']:W.market()
            if int(m)%3==2:W.rank()
            W.monthly_core()
        if hook:W.tmp.clear();W.root_scope=W.main;hook(W)
    techlag=1
def summary(W):
    v=W.main.v;b=collections.Counter()
    for s in W.main.ex['states']:b.update(s.ex['b'])
    return dict(gdp=round(v['gdp_total'],1),gdpc=round(v['gdp_per_capita'],2),prod=round(v['overall_productivity']),treas=round(v.get('treasury',0),2),rate=round(v.get('treasury_rate',0),3),inc=round(v.get('display_income',0),3),debt=round(v.get('debt',0),1),intr=round(v.get('interest_rate',0),2),unemp=round(v.get('total_unemployed_percentage_display',0),3),stab=round(W.stab(W.main),2),pp=round(W.main.ex['pp']),civ=b['industrial_complex'],mil=b['arms_factory'],off=b['offices'],agri=b['agriculture_district'],chip=b['microchip_plant'],comp=b['composite_plant'],net=b['internet_station'],infra=b['infrastructure'],fos=b['fossil_powerplant'],fuel=round(W.main.ex['fuel']/W.fuelcap(W.main),2),fh=round(W.fuelhour(W.main)),dry=W.main.ex.get('ndry',0),en=round(v.get('energy_difference_variable',0),1),ctax=v.get('corporate_tax_rate'),ptax=v.get('population_tax_rate'))
if __name__=='__main__':
    import time
    root=SP+('md203' if len(sys.argv)<3 else sys.argv[2]);t=time.time()
    W=World(root,sys.argv[1]);print('start',round(time.time()-t,1),'s',summary(W))
    print('ideas',sorted(W.main.ex['ideas'])[:60]);print('unknown effects',W.unk.most_common(25));print('unknown triggers',W.unkT.most_common(25));print('warn',W.warn.most_common(20))
    t=time.time()
    for i in range(20):W.step_week()
    print('20 weeks',round(time.time()-t,2),'s',summary(W));print('hist unknown',W.histunk.most_common(12));print('unknown effects',W.unk.most_common(25));print('unknown triggers',W.unkT.most_common(25));print('warn',W.warn.most_common(20))

def manycountries(W):
    """the world has more than one country: global.countries^num is read by the migration formula of the newer version"""
    n='calculate_migration_mechanic_values'
    if n not in W.E:return
    def r(x):
        if isinstance(x,(list,tuple)):return type(x)(r(y) for y in x)
        return '200' if x=='global.countries^num' else x
    b,c=W.E[n];W.E[n]=(r(b),c);W.cE.pop(n,None)
