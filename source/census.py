"""census.py OUT BUILD TAGS SEED YEARS [root=md203] : how often the mod did what (log lines without names and numbers)"""
import sys,re,collections,json;sys.path.insert(0,'.')
import world,focusx,warm
from multiprocessing import Pool
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};R=O.get('root','md203')
def one(a):
    b,t,s,y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;C=collections.Counter();st=world.World.step_week
    def step(W,*p,**k):
        n0=len(W.logs);r=st(W,*p,**k)
        for l in W.logs[n0:]:
            l=str(l)
            if 'AUTO ECONOMY' in l:
                l=re.sub(r'.*AUTO ECONOMY (\[.*?\]|\w+): ?','',l);l=re.sub(r'\[.*?\]|-?\d[\d.]*','#',l);l=re.sub(r' in [A-Z#].*| of [A-Z#].*| from [A-Z#].*| with [A-Z#].*','',l);C[l[:70]]+=1
        return r
    world.World.step_week=step
    try:focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=False,root=R)
    except Exception as e:C['ERROR '+repr(e)[:80]]+=1
    return t,dict(C)
if __name__=='__main__':
    o,b,T,s,y=[a for a in sys.argv[1:] if '=' not in a][:5];T=open(T).read().strip() if T.endswith('.txt') else T;warm.warm(focusx.SP+R,(focusx.SP+f'build/{b}/MD_Auto_Economy',));A=collections.Counter();N=collections.Counter()
    with Pool(4,maxtasksperchild=1) as p:
        for t,C in p.imap_unordered(one,[(b,t,s,y) for t in T.split(',')]):
            A.update(C)
            for k in C:N[k]+=1
    json.dump({k:(A[k],N[k]) for k in A},open(o,'w'));print(o,len(A),'kinds of lines')
