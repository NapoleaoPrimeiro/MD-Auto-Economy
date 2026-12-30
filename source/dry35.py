import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,collections,time
sys.path.insert(0,HERE)
from multiprocessing import Pool
def one(a):
    tag,yrs,mod=a
    import run10,world;sys.modules['__main__'].Data=world.Data
    W=run10.World(run10.SP+'md203',tag);W.AUTOIMPORT=False;W.HANDOIL=False
    run10.loadmod(W,mod);W.warn.clear();m=W.main;W.run('MDAE_enable',m);lm=[W.G.v['month']]
    def h(W):
        if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
        W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
    D=collections.Counter();S={};k0=len(W.logs);F={};d0=0;g0=m.v['gdp_total'];out=[]
    for n in range(int(yrs*52.143)):
        W.step_week(h);y=2000+int(n/52.143);S.setdefault(y,[]).append(W.stab(m));d=m.ex.get('ndry',0);D[y]+=d-d0;d0=d
        if (n+1)%52==0:
            L=[l for _,l in W.logs[k0:]];k0=len(W.logs)
            F[y]=(sum('leased a civ' in l for l in L),sum('gave a leased' in l for l in L),sum('tax now' in l for l in L))
    return tag,round(m.v['gdp_total']/g0,2),{y:D[y] for y in D if D[y]},{y:round(sum(x)/len(x),2) for y,x in S.items()},{y:round(min(x),2) for y,x in S.items()},F,m.ex.get('imp'),dict(getattr(W,'prot',{}))
if __name__=='__main__':
    t=time.time();mod=sys.argv[1];yrs=float(sys.argv[2]);tags=sys.argv[3].split(',')
    with Pool(4) as p:
        for tag,x,D,S,Sm,F,imp,pr in p.imap_unordered(one,[(t,yrs,mod) for t in tags],1):
            print(tag,'x%s'%x,'days without fuel:',sum(D.values()),D);print('    mean stability per year',list(S.values()));print('    lowest per year       ',list(Sm.values()));print('    leases/returns/taxes per year',list(F.values()));print('    imports',imp,'protests',pr,flush=True)
    print('time',round(time.time()-t))
