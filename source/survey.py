"""survey.py OUT YEARS TAGS|FILE SEED BUILD.. [events] [p=4] [root=md203] : one game per country and build; counts the weeks in which something is wrong
(no fuel, power shortage, power restrictions, low stability, protests, revolt, collapse mission, much unspent Political Power)"""
import sys,json,os;sys.path.insert(0,'.')
import world,focusx,warm,collections
from multiprocessing import Pool
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};ROOT=O.get('root','md203')
def one(a):
    b,t,s,y,ev=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;st=world.World.step_week;c=collections.Counter();Y=[];n=[0];g0=[0];H={}
    def step(W,*p,**k):
        r=st(W,*p,**k);H['W']=W;me=W.main;v=me.v;n[0]+=1;I=me.ex['ideas'];m=me.ex['missions']
        if n[0]==1:g0[0]=v['gdp_total']
        if v.get('energy_difference_variable',0)<-.02*max(v.get('energy_consumption',1),1):c['short']+=1
        if 'some_power_restrictions_spirit' in I:c['some']+=1
        if 'heavy_power_restrictions_spirit' in I:c['heavy']+=1
        if W.stab(me)<.3:c['lowstab']+=1
        if 'MD_incoming_protest_movement' in m:c['protest']+=1
        if 'MD_incoming_revolt' in m:c['revolt']+=1
        if 'bankruptcy_incoming_collapse' in m:c['mission']+=1
        if me.ex['pp']>1500:c['pp1500']+=1
        if me.ex['pp']<-50:c['ppneg']+=1
        if v.get('total_unemployed_percentage_display',0)<.005:c['nowork']+=1
        if 'depression' in I or 'recession' in I:c['slump']+=1
        if W.availciv(me)<3:c['nociv']+=1
        c['idle']=round(100*W.idleciv/max(W.totciv,1e-9))
        c['dry']=me.ex.get('ndry',0)
        if n[0]%52==0:Y.append(round(v['gdp_total'],2))
        return r
    world.World.step_week=step
    try:r=focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=ev,root=ROOT)
    except Exception:
        import traceback;return dict(t=t,m=b,s=s,err=traceback.format_exc()[-400:])
    bk=dict(r.get('bk') or {});W=H['W'];pr={k:v for k,v in dict(getattr(W,'prot',None) or {}).items() if k in('movements','ended','revolts','civil wars','revolt over','pacified','rebel states','fires paid','fires lost')}
    return dict(t=t,m=b,s=s,g0=round(g0[0],2),Y=Y,c=dict(c),bk=bk,d=r.get('debt'),pr=pr,ps=round(W.main.v.get('protest_strength',0)),st=round(W.stab(W.main),2))
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if '=' not in a and a!='events'];out,y,T,s,*B=A;T=(open(T).read().strip() if T.endswith('.txt') else T).replace('\n',',').split(',');T=[t.strip() for t in T if t.strip()]
    done={(r['m'],r['t'],r['s']) for r in map(json.loads,open(out)) if 'err' not in r} if os.path.exists(out) else set()
    warm.warm(focusx.SP+ROOT,mods=tuple(focusx.SP+f'build/{b}/MD_Auto_Economy' for b in B))
    with Pool(int(O.get('p',4)),maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,[(b,t,s,y,'events' in sys.argv) for t in T for b in B if (b,t,s) not in done]):open(out,'a').write(json.dumps(r)+'\n')
