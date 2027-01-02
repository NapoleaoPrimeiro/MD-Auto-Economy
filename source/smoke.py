# smoke.py BUILD WEEKS PROCS: the mod in every country, looks for crashes, unknown effects/conditions and wrong variables
import sys,json,collections;sys.path.insert(0,'.')
import world,run10,focusx
from multiprocessing import Pool
def one(a):
    b,t,n=a
    try:
        sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE)
        W=run10.World(run10.SP+'md203',t,seed=1);W.AUTOIMPORT=False;W.HANDOIL=False;u0=dict(W.unk);t0=dict(W.unkT);run10.loadmod(W,run10.SP+f'build/{b}/MD_Auto_Economy');m=W.main;W.unk.clear();W.unkT.clear();W.warn.clear()
        g0=m.v['gdp_total'];d0=m.v.get('debt',0);W.run('MDAE_enable',m);unk=collections.Counter()
        def h(W):
            W.tmp.clear();a=dict(W.unk),dict(W.unkT);W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
            for x,y in((W.unk,a[0]),(W.unkT,a[1])):
                for k in x:
                    if x[k]!=y.get(k,0):unk[k]+=1
        for i in range(n):W.step_week(h)
        bad=[k for k,x in m.v.items() if isinstance(x,float) and (x!=x or abs(x)>1e12)]
        return t,round(m.v['gdp_total']/g0,3),dict(unk),dict(W.warn),bad,None
    except Exception:
        import traceback;return t,0,{},{},[],traceback.format_exc()[-400:]
if __name__=='__main__':
    b,n,p=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=open('all231.txt').read().replace('\n','').replace(' ','').split(',')
    from stress import prime
    prime('md203',[run10.SP+f'build/{b}/MD_Auto_Economy'])
    with Pool(p,maxtasksperchild=8) as q:R=q.map(one,[(b,t,n) for t in T],1)
    json.dump(R,open(f'smoke_{b}.json','w'));U=collections.Counter();w=collections.Counter()
    for r in R:U.update(r[2]);w.update(r[3])
    print(b,'countries',len(R),'crashed',[(r[0],r[5]) for r in R if r[5]][:5],'bad numbers',[(r[0],r[4][:4]) for r in R if r[4]][:8]);print('unknown in mod',U.most_common(12));print('warn',w.most_common(12));g=sorted(r[1] for r in R);print('gdp x median',g[len(g)//2],'worst',sorted((r[1],r[0]) for r in R)[:8])
