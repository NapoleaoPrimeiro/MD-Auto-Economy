"""fdimodel.py : who invests where. The foreign investors of Millennium Dawn 2.0.3, all 231 countries at once, with the player's own country live inside the simulator.
Rules: events/investments_events.txt (.500), 00_investment_targets_effects.txt, 99_AI_investment_scripted_effects.txt, 99_investment_scripted_effects.txt.
Data: fdistat.json (statesnap.py: day one), w07e.json (every country played by the game's own AI scripts), opin.json (opin.py: opinions in 2000)."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import json,random,collections
SP=HERE
POW={'regional_power':(5,5,3),'large_power':(8,7,4),'great_power':(12,9,5),'super_power':(15,10,6)}
COR={'10':25,'09':20,'08':17.5,'07':15,'06':12.5,'05':10,'04':7.5,'03':5,'02':2,'01':0}
PRICE={1:12,2:12.5,3:12,4:5.5,5:20,8:5.25,9:5.25,10:4.65,12:5.2}
WORK={1:47500,2:52500,3:47500,4:17000,5:50000,8:5000,9:18000,10:10000,12:16500}
BLD={1:'industrial_complex',2:'arms_factory',3:'dockyard',4:'infrastructure',5:'offices',8:'air_base',9:'fuel_silo',10:'internet_station',12:'fossil_powerplant'}
SHARED={1,2,3,5}
NATO='USA BEL CAN DEN FRA ICE ITA LUX HOL NRY POR ENG GRE TUR GER SPR CZE HUN POL'.split();CSTO='SOV ARM BLR KAZ KYR TAJ'.split()
DEF=dict(dead=.42,        # part of global.countries that does not exist (2.0.3 draws from every tag, 231 of about 400 are alive)
    permread=False,       # 2.0.3 never reads permanent_investment_targets (fixed in the next version)
    friends=False,        # PREV = { has_opinion = { target = THIS value > 75 } } asks for the investor's opinion of ITSELF: nobody is ever found (same in the newer versions)
    failall=True,         # 2.0.3: one failed try blocks a country for every investor for 75 days
    aisign=1.5,           # agreements an AI power signs a year with others that would say yes
    aiinf=1.5,            # countries a year where an AI power starts to have influence
    accept=.9,spend=1.0)
class FDI:
    ST=YR=OP=OM=REG=None
    def __init__(F,W,opt=None):
        F.W=W;F.o=dict(DEF,**(opt or {}));F.r=random.Random(W.rng.random());C=FDI
        if C.ST is None:
            C.ST={r['tag']:r for r in json.load(open(SP+'fdistat.json'))};C.OP={k:v[0] for k,v in json.load(open(SP+'opin.json')).items()};C.REG={t:x[1] for t,x in json.load(open(SP+'gdp0.json')).items()}
            P={r['tag']:(r['power'] or [''])[0] for r in json.load(open(SP+'worldsnap2.json')) if 'err' not in r};C.PW={t:p for t,p in P.items() if p in POW}
            C.YR={t:[(y,x) for y,x in r] for t,s,r,i,e in json.load(open(SP+'w07e.json')) if not e}
            for t,L in C.YR.items():                    # the years after the run: go on growing as in its second half, at most 5 % a year
                a,b=L[len(L)//2][1],L[-1][1];n=L[-1][0]-L[len(L)//2][0];g=max(0,min(.05,(b['pc']/max(a['pc'],.01))**(1/max(n,.1))-1))
                for k in range(1,30):x=dict(b);x['pc']=b['pc']*(1+g)**k;x['gdp']=b['gdp']*(1+g)**k;L.append((L[len(L)-1][0]+1,x))
        me=W.main.ex['origtag'];F.me=me;F.inv=[t for t in C.PW if t!=me and t in C.ST]
        F.S={t:[dict(id=s['id'],pop=s['pop'],b=collections.Counter(s['b']),free=dict(s['free'])) for s in r['S']] for t,r in C.ST.items() if t!=me}
        F.inf={t:set(r['infl']) for t,r in C.ST.items()};F.act=collections.defaultdict(list);F.rec={};F.fail={};F.ti=set();F.tt=set();F.cash={};F.xdebt=collections.Counter();F.pend={}
        F.n=collections.Counter();F.log=[];F.cur={};F.yr=None;F.L={}
        F.refresh();F.targets()
    # ---- the other countries of the year
    def refresh(F):
        y=2000+F.W.day/365;q=int(y*4)
        if q==F.yr:return
        F.yr=q
        for t,r in FDI.ST.items():
            L=FDI.YR.get(t)
            if not L:F.cur[t]=dict(pc=r['pc'],gdp=r['gdp'],ct=r['tax'],avail=r['avail'],int=3,tre=1,rate=0,debt=r['gdp']*.5,un=r['un']);continue
            k=max((i for i,(a,_) in enumerate(L) if a<=y),default=0);old=F.cur.get(t);F.cur[t]=x=L[k][1]
            if t in F.S and old is not None and old is not x:   # what the country itself has built since
                for b,n in(('industrial_complex','civt'),('offices','off'),('infrastructure','inf'),('internet_station','net')):
                    for _ in range(int(x.get(n,0)-old.get(n,0))):
                        O=[s for s in F.S[t] if s['free'].get(b,0)>0]
                        if not O:break
                        F.add(F.r.choice(O),b)
    def add(F,s,b):
        s['b'][b]+=1;s['free'][b]=s['free'].get(b,0)-1
        if b in('industrial_complex','offices','arms_factory','dockyard'):
            for z in('industrial_complex','offices','arms_factory','dockyard'):
                if z!=b:s['free'][z]=s['free'].get(z,0)-1
    def opin(F,a,b):
        x=FDI.OP.get(f'{a}>{b}',0)
        if F.me in(a,b):
            T=F.W.tags;p,q=T.get(a),T.get(b);return x+(F.W.opval(p,q) if p is not None and q is not None else 0)
        return x+30*((a,b) in F.ti)+25*((a,b) in F.tt)
    def ally(F,a,b):return (a in NATO and b in NATO) or (a in CSTO and b in CSTO)
    def treaty(F,i,kind):
        """does our own country have this agreement with i? (flags that the game's script sets)"""
        W=F.W;c=W.tags.get(i);return bool(c) and W.flag(W.main,f'{kind}@{c.id}')
    def yes(F,a,b):
        """would b sign with a? (ai_acceptance of both agreements, regular difficulty)"""
        A,B=FDI.ST[a],FDI.ST[b];return -25+5*(A['gov']==B['gov'])+.1*F.opin(b,a)+10*(A['nato'] and B['nato'])+15*(A['eu'] and B['eu'])+10*F.ally(a,b)>0
    # ---- once a year: whom to look at (00_investment_targets_effects.txt)
    def targets(F):
        A=list(FDI.ST);me=F.me
        for i in F.inv:
            a,b,c=POW[FDI.PW[i]];S=set();fr=[t for t in A if t!=i and F.opin(i,t)>75] if F.o['friends'] else []
            for _ in range(a):
                if F.r.random()>F.o['dead']:
                    t=F.r.choice(A)
                    if t!=i and (not F.o['friends'] or F.opin(i,t)>-25):S.add(t)
            for _ in range(b):
                if fr:S.add(F.r.choice(fr))
            al=[t for t in(NATO if i in NATO else CSTO if i in CSTO else()) if t!=i]
            for _ in range(c):
                if al:S.add(F.r.choice(al))
                elif fr:S.add(F.r.choice(fr))
            if F.o['permread']:
                S|={t for (x,t) in F.ti if x==i}
                if F.treaty(i,'mutual_investment_treaty_'):S.add(me)
            F.L[i]=S;c=F.W.tags.get(i)
            if c is not None:c.arr['investment_targets']=[float(F.W.tags[t].id) for t in S if t in F.W.tags]
    def sign(F):
        """AI powers sign agreements with each other and with smaller friends"""
        for i in F.inv:
            if F.r.random()<F.o['aisign']/12:
                L=[t for t in FDI.ST if t not in(i,F.me) and F.opin(t,i)>25 and ((i,t) not in F.ti or (i,t) not in F.tt) and F.yes(i,t)]
                if L:
                    t=F.r.choice(L);K=F.ti if (i,t) not in F.ti and (F.r.random()<.5 or (i,t) in F.tt) else F.tt;K|={(i,t),(t,i)};F.inf[i].add(t);F.inf[t].add(i);F.n['ai treaties']+=1
            if F.r.random()<F.o['aiinf']/12:
                t=F.r.choice([t for t in FDI.ST if t!=i and t!=F.me and (FDI.REG.get(t)==FDI.REG.get(i) or F.r.random()<.2)]);F.inf[t].add(i)
    # ---- AI_country_selection_calculation
    def live(F):
        W=F.W;m=W.main;v=m.v;I=m.ex['ideas'];nm=set()
        for x in m.arr.get('influence_array',[]):
            s=W.ids.get(x)
            if s is not None:nm.add(s.ex.get('origtag'))
        return dict(pc=v.get('gdp_per_capita',10),gdp=v['gdp_total'],ct=v.get('corporate_tax_rate',25),avail=W.availciv(m),rate=v.get('treasury_rate',0),int=v.get('interest_rate',0),un=v.get('total_unemployed_percentage_display',.05),
            cor=next((i[-2:] for i in I if i.startswith('corruption_level_')),'05'),nsa='non_state_actor' in I,rc=W.mod(m,'receiving_investment_cost_modifier'),rd=W.mod(m,'receiving_investment_duration_modifier'),inf=nm,
            civt=W.lvl(m,'industrial_complex'),mil=W.lvl(m,'arms_factory'),dock=W.lvl(m,'dockyard'),steel=W.produced(m,'steel'),en=v.get('energy_sum',1)/max(v.get('energy_consumption',1) or 1,.01))
    def score(F,i,t,me=None):
        ST=FDI.ST;A=ST[i];B=ST[t];x=me or F.cur[t];d=F.W.day;s=0.
        cor=x['cor'] if me else B['cor'];nsa=x['nsa'] if me else 'non_state_actor' in B['fac'];inf=x['inf'] if me else F.inf[t];rc,rd=(x['rc'],x['rd']) if me else (B['rc'],B['rd'])
        if nsa:s-=60
        if F.rec.get(t,-99)>d:s-=50
        if me and i in F.W.tags and F.W.flag(F.W.main,f'recently_refused_investment@{F.W.tags[i].id}'):s-=100
        if F.ally(i,t):s+=25
        if me:
            if F.treaty(i,'trade_agreement'):s+=25
            if F.treaty(i,'mutual_investment_treaty_'):s+=25
        else:s+=25*((i,t) in F.tt)+25*((i,t) in F.ti)
        s-=35*sum(1 for p in F.act[i] if p[1]==t)
        if i in inf:s+=40
        if t in F.inf[i] or (me and F.wehold(i)):s+=40
        s+=max(-75,min(75,.3*F.opin(t,i)))   # opinion@PREV in the scope of the target: what the target thinks of the investor
        if x['ct']>30:s-=.5*x['ct']
        s+=60-2*x['pc']-min(20,.002*x['gdp'])-COR.get(cor,10)
        if FDI.REG.get(i)==FDI.REG.get(t):s+=25
        if x['avail']<15 or x['rate']<1:s+=30
        s-=F.r.randint(25,75)
        return s*min(1.5,max(.5,1-rc+A['ic']))*min(1.5,max(.5,1+rd+A['idur']))
    def wehold(F,i):
        """our own country has influence in investor i"""
        c=F.W.tags.get(i);return c is not None and float(F.W.main.id) in c.arr.get('influence_array',())
    # ---- the best building in the best state of the chosen country
    def pick(F,i,t,me):
        W=F.W;A=FDI.ST[i];d=W.day;x=me or F.cur[t];B=FDI.ST[t]
        av=x['avail'];tax=x['ct'];pc=x['pc'];un=x['un'];popm=B['popm'];poor=-100 if un<(.02 if popm<30 else .01) else 0;best=(-1,None,None)
        if me:S=[(s,s.ex['pop']/1000,s.ex['b'],None) for s in W.main.ex['states'] if s.ex['cat']!='state_inhospitable']
        else:S=[(s,s['pop'],s['b'],s['free']) for s in F.S[t]]
        r=F.r.randint;mine={id(p[3]) for p in F.act[i]};y=2000+d/365;ci=x.get('civt',x.get('civ',0));mi=x.get('mil',0);na=x.get('dock',0);al=max(1,ci+mi+na);arms='defense_industry' in A['fac'];sea='maritime_industry' in A['fac'];air=arms or 'the_military' in A['fac'];en=x.get('en',B['en'])
        mz=150+10*((mi<15)+(mi<10)+(mi<5))-20-10*((av<15)+(av<10)+(av<5))-70*(mi/al>.45)-50*(un<.001)+10*(y>2004)+10*(y>2006)
        st=x.get('steel',150);nz=170+10*((na<15)+(na<10)+(na<5))-35-20*(st<200)-40*(st<100)-100*(x['gdp']<1000)-40*(x['int']>10.5)-50*(na>.2*al)-50*(un<.001)
        for s,pop,b,fr in S:
            if pop<50 or id(s) in mine:continue
            adj=-(20*(pop<100)+40*(pop<85)+80*(pop<60));P=F.pend.get(id(s),());sh=-15 if any(p in SHARED for p in P) else 0
            f=(lambda n,s=s:W.free(s,n)>0) if me else (lambda n,fr=fr:fr.get(n,0)>0)
            if me and W.flag(s,'currently_encouraged_investments'):adj+=20
            def rec(k,z):
                nonlocal best
                z+=adj+r(-15,15)
                if z>best[0]:best=(z,k,s)
            if f('industrial_complex'):
                rec(1,170-25*b.get('industrial_complex',0)-40*P.count(1)-5*(av>15)-10*(av>30)-15*(av>45)+poor+sh)
                rec(5,180+10*(tax>22)+15*(tax>27)+20*(tax>32)-25*b.get('offices',0)-40*P.count(5)-15*(av<1)-12*(av<5)-8*(av<10)-5*(av<15)-15*(pc<15)+poor+sh)
                if arms:rec(2,mz-25*b.get('arms_factory',0)-40*P.count(2)+sh)
                if sea and F.coast(s,me):rec(3,nz-25*b.get('dockyard',0)-40*P.count(3)+sh)
            if air and av>=15 and f('air_base'):rec(8,100+10*(mi>20)-25*b.get('air_base',0)-40*P.count(8)+15*F.coast(s,me))
            if en<1 and f('fossil_powerplant'):rec(12,90+15*(en<.95)+20*(en<.9)+25*(en<.85)+30*(en<.8)+40*(en<.7)-40*P.count(12))
            if f('infrastructure') and b.get('infrastructure',0)+P.count(4)<5:
                n=W.free(s,'industrial_complex') if me else fr.get('industrial_complex',0);rec(4,175-20*b.get('infrastructure',0)-15*((n<2)+(n<5)+(n<10)))
            if f('fuel_silo'):rec(9,140-30*b.get('fuel_silo',0)-40*P.count(9)-30-25*(av<10))
            if f('internet_station'):rec(10,125+5*(pop>100)+10*(pop>500)+10*(pop>1000)+10*(pop>2000)+10*(pop>4000)+15*(pop>6000)+15*(pc>20)+10*(pc>30)-25*b.get('internet_station',0)-40*P.count(10)-50*(pc<9.999)-100*(pc<5)+50*(b.get('infrastructure',0)==5))
        return best
    CO=None
    def coast(F,s,me):
        if FDI.CO is None:FDI.CO=F.W.coastal()
        return (s.id if me else s['id']) in FDI.CO
    def days(F,i,k,b,rd):
        A=FDI.ST[i];s=max(0,.6+A['bs'])+.15*b.get('infrastructure',0)+.05*b.get('internet_station',0);m=max(-1,rd+A['idur']);return WORK[k]/(75*max(.05,s+abs(m)))
    # ---- one week
    def week(F):
        """returns the offers our own country gets this week: (investor, building, state, days, price)"""
        W=F.W;d=W.day;out=[]
        if int((d-7)/365)!=int(d/365):F.targets()
        if int(d/30.4)!=int((d-7)/30.4):F.sign();F.refresh()
        for i in F.inv:                       # finished projects
            for p in [p for p in F.act[i] if p[0]<=d]:
                F.act[i].remove(p);P=F.pend.get(id(p[3]))
                if P and p[2] in P:P.remove(p[2])
                if p[1]!=F.me and p[3]['free'].get(BLD[p[2]],0)>0:F.add(p[3],BLD[p[2]])
        me=None
        for i in F.r.sample(F.inv,len(F.inv)):
            c=F.cur[i];g=c['gdp'];R=max(8*FDI.ST[i]['exp']*g/max(FDI.ST[i]['gdp'],.1),.02*g,1);k=F.cash.get(i,c['tre'])+c['rate']+1
            if k>R:F.xdebt[i]-=min(k-R,max(0,F.xdebt[i]));k=max(R,k*.98) if k>R else k
            if k<0:F.xdebt[i]+=1.01*(1.25*-k+.01*g);k=.25*-k+.01*g
            F.cash[i]=k;rate=c['int']+7*F.xdebt[i]/max(g,1)
            if rate>=8 or (c['debt']+F.xdebt[i])/max(g,1)>=2.5 or k<=5 or len(F.act[i])>=15 or F.r.random()>F.o['spend']:continue
            T=F.L[i]
            q=W.tags.get(i)
            if q is not None and float(W.main.id) in q.arr.get('investment_targets',()):T=T|{F.me}
            best=(-1,None)
            for t in T:
                if F.fail.get(t,-99)>d or F.fail.get((i,t),-99)>d:continue
                if t==F.me:
                    if W.flag(W.main,'int_auto_reject_investment_flag'):continue
                    me=me or F.live();z=F.score(i,t,me)
                else:z=F.score(i,t)
                if z>best[0]:best=(z,t)
            t=best[1]
            if t is None:F.n['no country']+=1;continue
            m=me if t==F.me else None;z,b,s=F.pick(i,t,m);A=FDI.ST[i];B=FDI.ST[t]
            if b is not None:
                rc,rd=(m['rc'],m['rd']) if m else (B['rc'],B['rd']);n=F.days(i,b,s.ex['b'] if m else s['b'],rd)
            if b is None or z<=100 or not 0<n<700:
                F.fail[t if F.o['failall'] else (i,t)]=d+75;F.n['no state' if b is None or z<=100 else 'too slow']+=1
                if m:F.n['us: '+('no state' if b is None or z<=100 else 'too slow')]+=1
                continue
            F.rec[t]=d+21;price=PRICE[b]*max(.1,1+rc+A['ic'])
            if m:
                F.n['us: offers']+=1
                if not W.flag(W.main,'int_auto_accept_investment_flag'):continue
                out.append((i,b,s,n,price));me=None
            elif F.r.random()>F.o['accept'] or F.cur[t]['int']>9.999:F.n['refused']+=1;continue
            else:F.inf[t].add(i)
            F.cash[i]-=price;F.act[i].append((d+n,t,b,s));F.pend.setdefault(id(s),[]).append(b);F.n['projects']+=1
        return out
