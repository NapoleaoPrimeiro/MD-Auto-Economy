"""focussim.py: plays national focuses in the simulator with Millennium Dawn's own rewards.
policy 'none' = no focuses, 'ai' = random by Millennium Dawn's own ai_will_do weights, 'best' = the focus that helps the economy most:
every reward is tried in a copy of the running game (fork) and compared with the same game without it."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,re,glob,json,time,pickle,random,collections
SP=HERE;sys.path.insert(0,SP)
from pdx import parse,Fr,isnum
import focusdata
def evindex(root):
    p=SP+'events_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the line below
    E={}
    for f in glob.glob(root+'/events/*.txt'):
        t=parse(open(f,encoding='utf-8-sig',errors='replace').read());c={k:v for k,_,v in t if k and k[0]=='@'}
        for k,_,b in t:
            if k=='country_event' and isinstance(b,list):
                i=[z for a,_,z in b if a=='id']
                if i:E[i[0]]=([z for a,_,z in b if a=='immediate'],[z for a,_,z in b if a=='option'],[z for a,_,z in b if a=='trigger'],c,any(a=='fire_only_once' and z=='yes' for a,_,z in b))
    pickle.dump(E,open(p,'wb'));return E
def mtth(root):
    """event -> its mean_time_to_happen block. For events that on_actions draw from random_events the engine uses this block as a factor on the weight (so say Millennium Dawn's own checking tools, tools/validation/validate_events.py)"""
    p=SP+'mtth_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the line below
    E={}
    for f in glob.glob(root+'/events/*.txt'):
        for k,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
            if k=='country_event' and isinstance(b,list):
                i=[z for a,_,z in b if a=='id'];m=[z for a,_,z in b if a=='mean_time_to_happen' and isinstance(z,list)]
                if i and m:E[i[0]]=[q for q in m[0] if q[0] not in('days','months','years')]
    pickle.dump(E,open(p,'wb'));return E
ECO=['GENERIC_'+x for x in('light_industry_investments','agricultural_district_subsidization','commercialized_agriculture_investments','ease_of_business_reforms','political_reform','cabinet_reform','attract_foreign_investors','encourage_more_commercial_agriculture','a_new_breadbasket','anti_corruption_reforms','mobilize_the_working_class','satisfy_the_middle_class','developmentalism')]
def W0R(F):return F.W.R
FORCE={}   # country -> focus tree it plays instead of its first one (Australia gets a new tree with every new government)
class Focus:
    ANS=None   # answers to events: {event: number of the option} or a function (event, number of options) -> number or None
    def __init__(F,W,policy,weekly,seed=1,H=104,every=(0,3,7,13,21),procs=1):
        F.W=W;F.me=W.main;F.policy=policy;F.weekly=weekly;F.rng=random.Random(seed);F.H=H;F.every=every;F.procs=procs
        T,D=focusdata.load(W.root);best=(-1,None);f=Fr(F.me);F.log=[];F.V={};F.vday=-10**9;F.cur=None;F.left=0;F.idle=0;F.nev=collections.Counter();F.nans=collections.Counter();F.evs=evindex(W.root);F.depth=0;F.wait=0;F.asked=();F.names=set();F.nval=0;F.top=[];F.bad=collections.Counter();F.queue=[];F.once=set();F.CE={};F.evmoney=0.0
        om=W.mod
        STAB=W.STAB
        def mod(s,name,f=None):
            q=F.names
            if q is not None:q.add(name)
            # the usual case, without a second call: a country whose sums are up to date
            if s is not None and not W.mdirty and s.kind=='c':
                e=s.ex;c=e['cache']
                if '_' in c:
                    t=c.get(name,0.0);D=e['dyn']
                    if D:
                        z=W.dynidx(D).get(name)
                        if z:
                            for x in z:t+=x if x.__class__ is float else W.dynval(s,x)
                    if name in STAB:t+=W.stabmod(s,name)
                    return t
            return om(s,name,f)
        W.mod=mod
        for t in T:
            w=F.weight(t['country'],t['c'],f)
            if w>best[0]:best=(w,t)
        F.tree=next((t for t in T if t['id']==FORCE.get(W.main.ex['origtag'])),best[1]);F.X={i:D[i] for i in F.tree['ids'] if i in D};F.done=F.me.ex['focus'];F.C={}
        F.mx=collections.defaultdict(set)
        for i,x in F.X.items():
            for j in x['mx']:F.mx[i].add(j);F.mx[j].add(i)
        old=W.effects['country_event']
        def ev(o,v,c):
            h=old(o,v,c);d={'id':v} if isinstance(v,str) else {a:z for a,_,z in v}
            return lambda fr:F.event(d['id'],fr,d) if W.reason=='focus' and d['id'] not in W.evhook and fr.s is F.me else h(fr)
        W.effects['country_event']=ev
        d1=W.day1;fake=('BRA_idea_crippled_currency_one','BRA_idea_crippled_currency_two','TUR_no_economic_plan','EGY_broken_economy_idea','IND_rupiah_crisis','IND_asian_crisis')
        def day1():
            hold=[i for i in fake if W.day==539 and policy!='none' and i in F.me.ex['ideas']]   # the simulator drops these ideas at day 540 for games without focuses
            for i in hold:F.me.ex['ideas'].discard(i)
            d1()
            for i in hold:F.me.ex['ideas'].add(i);W.mdirty=True
            F.daily()
            if F.policy!='none':F.tick()
        W.day1=day1
    def num(F,x,c,f):
        x=c.get(x,x)
        try:return float(x)
        except (TypeError,ValueError):
            try:return float(F.W.val(x,c)(f))
            except Exception:return 1.0
    def weight(F,b,c,f):
        s=1.0
        for k,o,v in b or []:
            if k in('factor','base'):s=F.num(v,c,f)
            elif k=='add':s+=F.num(v,c,f)
            elif k=='modifier':
                tr=[z for z in v if z[0] not in('factor','add')]
                if not tr or F.W.trig(tr,{**F.W.consts,**c})(f):
                    for a,_,z in v:
                        if a=='factor':s*=F.num(z,c,f)
                        elif a=='add':s+=F.num(z,c,f)
        return s
    def weigh2(F,i):
        try:return F.weight(F.X[i]['will'],F.X[i]['c'],Fr(F.me))
        except Exception as e:F.bad['weight '+type(e).__name__+' '+str(e)[:60]]+=1;return 1.0
    def comp(F,i,k):
        q=(i,k)
        if q not in F.C:
            x=F.X[i];b=x[k];c={**F.W.consts,**x['c']}
            if k=='br':F.C[q]=[F.W.trig(z,c) for z in b]
            elif k in('av','by'):F.C[q]=F.W.trig(b,c) if b is not None else None
            else:F.C[q]=F.W.eff(b,c) if b else None
        return F.C[q]
    def pre(F,i):return all(any(q in F.done for q in g) for g in F.X[i]['pre'] if g)
    def shown(F,i):
        f=Fr(F.me)
        try:return all(t(f) for t in F.comp(i,'br'))
        except Exception as e:F.bad['branch '+type(e).__name__+' '+str(e)[:60]]+=1;return False
    def avail(F,i):
        F.W.tmp.clear()
        try:t=F.comp(i,'av');return t is None or bool(t(Fr(F.me)))
        except Exception as e:F.bad['available '+type(e).__name__+' '+str(e)[:60]]+=1;return False
    def free(F,i):return i not in F.done and not (F.mx[i]&F.done) and F.shown(i)
    def ready(F):return [i for i in F.X if F.free(i) and F.pre(i)]
    PLANS={}
    def plans(F):
        """Millennium Dawn's fixed focus lists for the AI (common/ai_strategy_plans); which one is used is drawn at the start in 999_game_rules_on_actions.txt"""
        W=F.W;t=W.main.ex.get('origtag') or W.main.ex.get('tag');r=W.root
        if r not in Focus.PLANS:
            P=[];S=collections.defaultdict(list)
            for p in sorted(glob.glob(r+'/common/ai_strategy_plans/*.txt')):
                x=parse(open(p,encoding='utf-8-sig',errors='replace').read());c={k:v for k,_,v in x if k and k[0]=='@'}
                P+=[(k,v,c) for k,_,v in x if isinstance(v,list)]
            for p in glob.glob(r+'/common/on_actions/999*.txt'):
                for k,_,b in parse(open(p,encoding='utf-8-sig',errors='replace').read()):
                    for a,_,x in b if k=='on_actions' else ():
                        for q,_,y in x if a=='on_startup' else ():
                            def walk(l):
                                for n,_,z in l:
                                    if isinstance(z,list):
                                        if re.match(r'[A-Z]{3}$',n) and 'FOCUS_PATH' in repr(z):S[n].append(z)
                                        elif n not in('limit',):walk(z)
                            walk(y)
            Focus.PLANS[r]=(P,dict(S))
        P,S=Focus.PLANS[r];W.root_scope=W.main
        for b in S.get(t,()):W.tmp.clear();W.eff(b,W.consts)(Fr(W.main))
        out=[]
        for k,v,c in P:
            d={a:z for a,_,z in v}
            if 'ai_national_focuses' not in d and 'focus_factors' not in d:continue
            al=d.get('allowed')
            if al is not None:
                if t not in repr(al) or not W.trig(al,c)(Fr(W.main)):continue
            out.append((k,W.trig(d['enable'],c) if d.get('enable') else None,W.trig(d['abort'],c) if d.get('abort') else None,[z if not n else n for n,_,z in d.get('ai_national_focuses',[])],{n:float(z) for n,_,z in d.get('focus_factors',[]) if isnum(z)}))
        return out
    def plan(F):
        if getattr(F,'PL',None) is None:F.PL=F.plans()
        L=[];Q={}
        for k,en,ab,l,q in F.PL:
            try:
                if en is not None and not en(Fr(F.me)):continue
                if ab is not None and ab(Fr(F.me)):continue
            except Exception as e:F.bad['plan '+type(e).__name__]+=1;continue
            L+=l
            for i,x in q.items():Q[i]=Q.get(i,1)*x
        return L,Q
    def run(F,b):
        W=F.W;W.tmp.clear();W.root_scope=F.me;W.from_scope=None;r=W.reason;W.reason='focus'
        try:
            if b:b(Fr(F.me))
        except Exception as e:F.bad[type(e).__name__+' '+str(e)[:60]]+=1
        finally:W.reason=r;W.tmp.clear()
    def event(F,i,fr,d=None):
        """one event for the player's country: its trigger, what it does at once, and one option by Millennium Dawn's own ai_chance weights"""
        W=F.W;n=0
        for k in('days','months','hours'):
            if d and k in d:n+=F.num(d[k],W.consts,fr)*{'days':1,'months':30,'hours':1/24}[k]
        if d and 'random_days' in d:n+=F.rng.random()*F.num(d['random_days'],W.consts,fr)
        if n>=1:F.queue.append((W.day+int(n),i));return
        if i not in F.evs or F.depth>4 or i in F.once:return
        F.nev[i]+=1   # counts what really happens, not the attempts
        if i not in F.CE:
            im,op,tr,c,once=F.evs[i];c={**W.consts,**c}
            F.CE[i]=(W.trig(tr[0],c) if tr else None,[W.eff(b,c) for b in im],[([W.trig(z,c) for a,_,z in b if a=='trigger'],next((z for a,_,z in b if a=='ai_chance'),None),W.eff([z for z in b if z[0] not in('name','ai_chance','trigger','original_recipient_only')],c)) for b in op],c,once)
        tr,im,op,c,once=F.CE[i];keep=dict(W.tmp);W.tmp.clear();F.depth+=1
        try:
            if tr and not tr(fr):F.nev[i]-=1;return
            if once:F.once.add(i)
            for b in im:b(fr)
            O=[(max(0.0,F.weight(w,c,fr)) if w is not None else 1.0,b) for t,w,b in op if all(x(fr) for x in t)]
            if O:
                x=F.rng.random()*sum(w for w,_ in O);pick=O[0][1]
                for w,b in O:
                    x-=w
                    if w>0 and x<=0:pick=b;break
                if F.ANS and len(O)>1:   # the player knows a better answer than the computer's
                    k=F.ANS(i,len(op)) if callable(F.ANS) else F.ANS.get(i)
                    if k is not None and k<len(op) and all(x(fr) for x in op[k][0]):pick=op[k][2];F.nans[(i,k)]+=1
                a=F.net();pick(fr);F.evmoney+=F.net()-a
        except Exception as e:F.bad['event '+type(e).__name__+' '+str(e)[:50]]+=1
        finally:F.depth-=1;W.tmp.clear();W.tmp.update(keep)
    def net(F):v=F.me.v;return v.get('treasury',0)-v.get('debt',0)
    def finish(F,i,reward=True):
        F.done.add(i)
        if reward:F.run(F.comp(i,'rw'))
    def bypass(F):
        n=True
        while n:
            n=False
            for i in F.ready():
                try:t=F.comp(i,'by');t=t and t(Fr(F.me))
                except Exception as e:F.bad['bypass '+type(e).__name__+' '+str(e)[:60]]+=1;t=False
                if t:F.finish(i,False);F.log.append((round(F.W.day/365+2000,2),'('+i+')'));n=True
    def daily(F):pass
    def tick(F):
        W=F.W
        if F.cur:
            F.me.ex['pp']-=1;F.left-=1
            if F.left<=0:
                i=F.cur;F.cur=None;F.finish(i);F.log.append((round(W.day/365+2000,2),i))
        if not F.cur:
            if F.wait>0:F.wait-=1;F.idle+=1;return
            F.bypass();i=F.choose()
            if i is None:F.wait=30;F.idle+=1;return
            F.cur=i;F.left=max(1,round(F.X[i]['cost']*7));F.run(F.comp(i,'sel'))
    # ---- which focus next
    def choose(F):
        if F.policy=='eco':   # a simple rule a player can follow: first factory and jobs, then the other money focuses, then what the game AI likes
            for i in ECO:
                if i in F.X and i not in F.done:
                    memo={};p=F.path(i,memo,())
                    r=[k for k in (p or ()) if F.pre(k) and F.avail(k)]
                    if r and (F.avail(i) or len(p)>1):return min(r,key=lambda k:F.X[k]['cost'])
        if F.policy in('ai','eco'):
            L,Q=F.plan() if F.policy=='ai' and W0R(F).get('plans',True) else ([],{})
            Z=[i for i in F.ready() if F.avail(i)];z=set(Z)
            for i in L:
                if i in z and F.weigh2(i)>0:return i
            R=[(i,max(0.0,F.weigh2(i)*Q.get(i,1))) for i in Z];s=sum(w for _,w in R)
            if s<=0:return R[0][0] if R else None
            x=F.rng.random()*s
            for i,w in R:
                x-=w
                if x<=0:return i
            return R[-1][0]
        if F.W.day<56:return None   # eight weeks to learn which modifiers the economy uses
        if F.nval<len(F.every) and F.W.day>=F.every[F.nval]*365:F.values()
        best=(0.0,None);memo={}
        for i in F.X:
            if not F.free(i):continue
            p=F.path(i,memo,())
            if p is None:continue
            v=sum(F.V.get(k,0.0) for k in p);c=sum(F.X[k]['cost'] for k in p);r=[k for k in p if F.pre(k) and F.avail(k)]
            if not r:continue
            s=v/c*(1 if all(F.avail(k) for k in p if k!=i) else .5)
            if s>best[0]+1e-9:best=(s,r[0])
        if best[1]:return best[1]
        R=[(F.V.get(i,0.0),i) for i in F.ready() if F.avail(i)];R=[x for x in R if x[0]>=-.0005]
        return max(R)[1] if R else None
    def path(F,i,memo,st):
        """cheapest set of open focuses that leads to i"""
        if i in memo:return memo[i]
        if i in st or i not in F.X or not F.free(i):return None
        s={i}
        for g in F.X[i]['pre']:
            if not g or any(q in F.done for q in g):continue
            o=[p for p in (F.path(q,memo,st+(i,)) for q in g) if p is not None]
            if not o:
                if not st:memo[i]=None
                return None
            s|=min(o,key=lambda p:sum(F.X[k]['cost'] for k in p))
        for k in s:
            if F.mx[k]&s:return None
        if not st:memo[i]=s
        return s
    def state(F):
        """everything the economy looks at; opinions, army and flags are left out"""
        W=F.W;me=F.me;v=me.v;b=collections.Counter()
        for s in me.ex['states']:
            b.update(s.ex['b']);b['extra']+=s.ex['extra'];b['pop']+=round(s.ex['pop'])
            for n in F.asked:
                x=W.mod(s,n)
                if x:b['m_'+n]+=round(x,4)
            b['p']+=round(s.v.get('productivity_state_var',0),3)
        return (tuple(round(v.get(k,0) or 0,4) for k in F.MONEY),tuple(sorted(b.items())),tuple(sorted(me.ex['off'].items())),len(W.queue),frozenset(me.ex['techs']),me.ex['slots'],round(W.stab(me),4),round(me.ex['ws'],4),round(me.ex['pp']),frozenset(me.ex['missions']),
            tuple(round(W.mod(me,n),5) for n in F.asked),tuple(sorted((k,round(z,3)) for k,z in v.items() if isinstance(z,float) and k.startswith(('expected_','productivity','domestic_influence','corporate_tax','population_tax','education','health','social','policing','bureau')))))
    MONEY=('treasury','debt','int_investments','overall_productivity')
    def look(F,i):
        """in a fork: worth of the reward after H weeks in shares of GDP: money at once, running balance without interest (so the date of a bankruptcy does not matter) and GDP"""
        W=F.W;me=F.me;v=me.v;F.policy='none';F.log=[];net=lambda:v.get('treasury',0)-v.get('debt',0);one=0.0;run=0.0
        if i:
            a=F.state();x=net()
            try:F.finish(i)
            except Exception as e:return ('err',type(e).__name__+' '+str(e)[:80])
            if F.state()==a:return None
            one=net()-x
        for _ in range(F.H):W.step_week(F.weekly);run+=v.get('treasury_rate',0)+v.get('debt_rate',0)
        return (one+run,v['gdp_total'],me.ex['pp'])
    def values(F):
        F.nval+=1
        if F.names is not None:F.asked=tuple(sorted(F.names));F.names=None;F.W.__dict__.pop('mod')
        todo=[None]+[i for i in F.X if i not in F.done and not (F.mx[i]&F.done) and F.X[i]['rw'] and F.shown(i)];R={};run={}
        sys.stdout.flush()
        while todo or run:
            while todo and len(run)<F.procs:
                i=todo.pop(0);r,w=os.pipe();pid=os.fork()
                if pid==0:
                    try:
                        os.close(r);x=F.look(i)
                    except BaseException as e:x=('err',type(e).__name__+str(e)[:80])
                    try:os.write(w,json.dumps(x).encode())
                    finally:os._exit(0)
                os.close(w);run[pid]=(i,r)
            pid,_=os.wait();i,r=run.pop(pid);s=b''
            while True:
                z=os.read(r,65536)
                if not z:break
                s+=z
            os.close(r);R[i]=json.loads(s) if s else ['err','no answer']
        b=R.pop(None);F.V={};F.errs=[(i,x[1]) for i,x in R.items() if x and x[0]=='err']
        for i,x in R.items():
            if x and x[0]!='err':F.V[i]=((x[0]-b[0])+(x[1]-b[1]))/max(b[1],.05)
        F.tested=sum(1 for x in R.values() if x);F.top.append((round(F.W.day/365+2000,1),len(R),F.tested,[(i,round(100*x,1)) for i,x in sorted(F.V.items(),key=lambda z:-z[1])[:6]],[(i,round(100*x,1)) for i,x in sorted(F.V.items(),key=lambda z:z[1])[:3]]))
def play(tag,years,policy,mod,seed=1,H=104,every=(0,3,7,13,21),procs=1,root='md203',stop=False):
    import run10,world;sys.modules['__main__'].Data=world.Data
    W=run10.World(run10.SP+root,tag);W.AUTOIMPORT=False;W.HANDOIL=False;run10.loadmod(W,mod);m=W.main;W.unk.clear();W.unkT.clear();W.run('MDAE_enable',m);v=m.v;lm=[W.G.v['month']]
    def h(W):
        if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
        W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
    F=Focus(W,policy,h,seed,H,every,procs);zero=None;d=[round(100*v.get('debt',0)/v['gdp_total'],1)];g=[round(v['gdp_total'],2)];cuts=[];last=0
    for n in range(1,int(years*52.143)+1):
        W.step_week(h);c=W.bkn['collapse']
        if c>last:cuts.append(2000+int(n/52.143));last=c
        if n%52==0:
            d.append(round(100*v.get('debt',0)/v['gdp_total'],1));g.append(round(v['gdp_total'],2))
        if v.get('debt',0)/v['gdp_total']>=.005:zero=None
        elif zero is None:zero=round(2000+n/52.143,1)
        if stop and zero and n>=521:break
    return dict(tag=tag,policy=policy,seed=seed,tree=F.tree['id'],zero=zero,debt=d,gdp=g,cuts=cuts,nf=sum(not i.startswith('(') for _,i in F.log),log=F.log,idle=F.idle,ev=F.nev.most_common(12),unk=W.unk.most_common(14),unkT=W.unkT.most_common(14),errs=getattr(F,'errs',[])[:5],bad=F.bad.most_common(9),top=F.top)
if __name__=='__main__':
    t=time.time();r=play(sys.argv[1],float(sys.argv[2]),sys.argv[3],SP+'build/F/MD_Auto_Economy',procs=int(sys.argv[4]) if len(sys.argv)>4 else 1)
    for k,z in r.items():print(k,z if k!='log' else ' '.join(f'{a}:{b}' for a,b in z)[:3000])
    print('time',round(time.time()-t,1))
