"""refused.py BUILD TAGS SEED YEARS [root=md203] : which moves Millennium Dawn refused, and how often; longest time without any move although Political Power was there"""
import sys,re,collections;sys.path.insert(0,'.')
import world,focusx,warm
from multiprocessing import Pool
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};R=O.get('root','md203')
def one(a):
    b,t,s,y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;st=world.World.step_week;C=collections.Counter();q=dict(m=0,n=0,best=0,when=0);L=[]
    def step(W,*p,**k):
        n0=len(W.logs);r=st(W,*p,**k);v=W.main.v
        for l in W.logs[n0:]:
            m=re.search(r'could not do move (\d+)',str(l))
            if m:C[int(m.group(1))]+=1;L.append((round(2000+W.day/365,1),int(m.group(1))))
        if v.get('MDAE_moves',0)!=q['m']:q['m']=v.get('MDAE_moves',0);q['n']=0
        elif v.get('MDAE_goal',0) and (W.main.ex.get('pp',0) or v.get('political_power',0))>v.get('MDAE_goal_cost',0)+60:
            q['n']+=1
            if q['n']>q['best']:q['best']=q['n'];q['when']=round(2000+W.day/365,1);q['g']=v.get('MDAE_goal',0)
        else:q['n']=0
        return r
    world.World.step_week=step
    try:focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events='events' in sys.argv,root=R)
    except Exception as e:return t,repr(e)[:100],q,L
    return t,dict(C),q,L
if __name__=='__main__':
    b,T,s,y=[a for a in sys.argv[1:] if '=' not in a and a!='events'][:4];T=open(T).read().strip() if T.endswith('.txt') else T;warm.warm(focusx.SP+R,(focusx.SP+f'build/{b}/MD_Auto_Economy',));A=collections.Counter()
    with Pool(4,maxtasksperchild=1) as p:
        for t,C,q,L in p.imap(one,[(b,t,s,y) for t in T.split(',')]):
            if isinstance(C,dict):A.update(C)
            if C or q['best']>3:print(t,C,'| idle',q['best'],'weeks',q['when'],'goal',q.get('g'),L[:4])
    print('all',dict(A))
