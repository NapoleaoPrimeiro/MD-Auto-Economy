"""tune.py OUT YEARS TAGS set1 set2 ... : one score per set of numbers, written as each set finishes
score = mean log growth at years 3,5,7,10(,15,20) - 0.3 per civil war - 0.15 per revolt - 0.4 x mean stability shortfall below 35% - 0.2 when debt > 150%"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,math,time
sys.path.insert(0,HERE)
from batch import *
def score(r):
    if r[2] is None:return None
    g=r[2];ys=[y for y in(3,5,7,10,15,20) if y<len(g)]
    a=sum(math.log(g[y]/g[0]) for y in ys)/len(ys);p=r[4]
    st=r[10];low=sum(max(0,.35-s) for s in st[1:])/max(1,len(st)-1)
    return a-0.3*p.get('civil wars',0)-0.15*p.get('revolts',0)-0.4*low-(0.2 if r[5]>150 else 0),math.log(g[-1]/g[0]),st[-1],low,p.get('revolts',0),p.get('civil wars',0)
if __name__=='__main__':
    out=open(sys.argv[1],'w');yr=float(sys.argv[2]);tags=sys.argv[3].split(',');sets=sys.argv[4:]
    M=mods(sets);big={'USA':9,'CHI':8,'SOV':8,'IND':7,'BRA':4,'GER':4}
    with Pool(int(__import__("os").environ.get("NP","3")),maxtasksperchild=12) as p:
        for k,d in M:
            t=time.time();J=sorted([(t_,yr,d,k,k in('none','old'),'md203') for t_ in tags],key=lambda j:-big.get(j[0],1))
            R=[(r[1],score(r)) for r in p.imap_unordered(one,J,chunksize=1)];ok=[s for _,s in R if s]
            n=len(ok);m=[sum(s[i] for s in ok)/n for i in range(6)]
            out.write(f"{m[0]:+.4f} growth x{math.exp(m[1]):.3f} stab {m[2]:.2f} short {m[3]:.3f} revolts {m[4]*n:.0f} wars {m[5]*n:.0f} err {len(R)-n} | {k} | {' '.join(f'{t_}:{s[0]:.2f}' for t_,s in sorted(R) if s)} ({time.time()-t:.0f}s)\n");out.flush()
    out.write('done\n');out.close()
