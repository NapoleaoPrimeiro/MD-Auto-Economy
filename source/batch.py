"""batch.py YEARS TAG,TAG.. ['{"param":x}' ...]  -> GDP path and health of every country for each set of numbers"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,os,subprocess,hashlib,time
from multiprocessing import Pool
SP=HERE
sys.path.insert(0,SP)
def one(a):
    tag,yr,mod,key,auto,root=a
    try:
        import run10,world;sys.modules['__main__'].Data=world.Data
        W,o=run10.run(tag,yr,mod,root=root,auto=auto)
        v=W.main.v;p=dict(getattr(W,'prot',{}));g=[x['gdp'] for x in o]
        extra=run10.short(W) if yr<=0 else ''
        return key,tag,g,W.stab(W.main),p,100*v.get('debt',0)/v['gdp_total'],W.main.ex['pp'],100*W.idleciv/W.totciv,100*v.get('treasury',0)/v['gdp_total'],W.main.ex.get('ndry',0),[x.get('stab',0) for x in o],W.warn.most_common(3),sum(W.unk.values())
    except Exception as e:
        import traceback;return key,tag,None,traceback.format_exc()[-600:]
def mods(sets):
    out=[]
    for s in sets:
        if s in('none','old'):out.append((s,None if s=='none' else HERE+'old/MD_Auto_Economy'));continue
        d=SP+'out_try/m_'+hashlib.md5(s.encode()).hexdigest()[:8]
        subprocess.run([sys.executable,SP+'gen10d.py',d],env={**os.environ,'MDP':s},check=True,stdout=subprocess.DEVNULL)
        out.append((s,d))
    return out
if __name__=='__main__':
    t=time.time();yr=float(sys.argv[1]);tags=sys.argv[2].split(',');sets=[a for a in sys.argv[3:] if not a.startswith('root=')] or ['{}'];root=([a[5:] for a in sys.argv if a.startswith('root=')] or ['md203'])[0]
    M=mods(sets);J=[(t_,yr,d,k,k in('none','old'),root) for k,d in M for t_ in tags]
    big={'USA':9,'CHI':8,'SOV':8,'IND':7,'BRA':4,'GER':4}
    J.sort(key=lambda j:-big.get(j[0],1))
    with Pool(4) as p:R=list(p.imap_unordered(one,J,chunksize=1))
    import math
    for k,d in M:
        L=sorted([r for r in R if r[0]==k],key=lambda r:tags.index(r[1]));tot=0;n=0
        print('##',k)
        for r in L:
            if r[2] is None:print(r[1],'ERROR',r[3]);continue
            g=r[2];ys=[y for y in(1,2,3,5,7,10,15,20,25,30,35) if y<len(g)]
            tot+=math.log(g[-1]/g[0]);n+=1
            print(f"{r[1]} {g[0]:.0f} -> "+' '.join(f'{g[y]:.0f}' for y in ys)+f" | x{g[-1]/g[0]:.2f} stab {r[3]:.2f} low {min(r[10]):.2f} debt% {r[5]:.0f} cash% {r[8]:.0f} pp {r[6]:.0f} idle% {r[7]:.0f} dry {r[9]} {r[4] if r[4].get('revolts') else ''} {r[11] if r[11] else ''}")
        print(f'   mean growth factor {math.exp(tot/max(n,1)):.3f}   ({n} countries)')
    print('time',round(time.time()-t))
