"""bk.py MODDIR YEARS TAGS|all : countries that get Millennium Dawn's bankruptcy mission, and what the mod does meanwhile"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,collections,json,time
sys.path.insert(0,HERE)
from multiprocessing import Pool
import run10,world;sys.modules['__main__'].Data=world.Data
def one(a):
    tag,yr,mod=a
    ld=run10.loadmod;C=collections.Counter()
    def lm(W,d):
        def lease(f,body):
            n0=W.main.v.get('leased_factories',0);body(f);n1=W.main.v.get('leased_factories',0);b='bankruptcy_incoming_collapse' in W.main.ex['missions']
            if n1>n0:C['leases in bankruptcy' if b else 'leases']+=n1-n0
            if n1<n0:C['returns in bankruptcy' if b else 'returns']+=n0-n1
        W.hooks['MDAE_lease']=lease;ld(W,d)
    if mod:run10.loadmod=lm
    try:
        W,o=run10.run(tag,yr,mod,auto=not mod);v=W.main.v;g=[x['gdp'] for x in o]
        return tag,round(g[-1]/g[0],2),dict(W.bkn or {}),dict(C),round(100*v.get('debt',0)/v['gdp_total']),round(W.stab(W.main),2),dict(getattr(W,'prot',{})),round(W.main.ex['pp'])
    except Exception as e:
        import traceback;return tag,0,{'ERR':traceback.format_exc()[-300:]},{},0,0,{},0
    finally:run10.loadmod=ld
if __name__=='__main__':
    t=time.time();mod=None if sys.argv[1]=='none' else sys.argv[1];yr=float(sys.argv[2]);G=json.load(open(HERE+'gdp0.json'));T=list(G) if sys.argv[3]=='all' else sys.argv[3].split(',')
    from stress import prime
    if mod:prime('md203',[mod])
    with Pool(int(os.environ.get('MDAE_JOBS','4')),maxtasksperchild=12) as p:R=list(p.imap_unordered(one,[(x,yr,mod) for x in sorted(T,key=lambda t:-G.get(t,[0])[0])],chunksize=1))
    B=[r for r in R if r[2]];print(len(R),'countries,',len(B),'with the bankruptcy mission; leases during it:',sum(r[3].get('leases in bankruptcy',0) for r in B))
    for r in sorted(B,key=lambda r:-r[2].get('days',0)):print(f"  {r[0]} x{r[1]} {r[2]} {r[3]} debt {r[4]}% stab {r[5]} pp {r[7]} { {k:n for k,n in r[6].items() if k in('revolts','civil wars')} }")
    print('time',round(time.time()-t))
