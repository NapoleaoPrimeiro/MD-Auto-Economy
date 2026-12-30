# mt.py OUT YEARS PROCS BUILDS TAGS SEEDS   the mod with focuses and events (2.0.3), appended line by line
import sys,json;sys.path.insert(0,'.')
import world,run10,focusx
from multiprocessing import Pool
def one(a):
    b,t,s,Y=a
    try:
        sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE)
        r=focusx.play(t,Y,'wise',mod=focusx.SP+f'{b}/MD_Auto_Economy',seed=s)
        return b,t,s,{k:r[k] for k in r if isinstance(r[k],(list,dict,float,int,str))},None
    except Exception:
        import traceback;return b,t,s,None,traceback.format_exc()[-500:]
if __name__=='__main__':
    out,Y,n,B,T,S=sys.argv[1:7];Y=float(Y);Y=int(Y) if Y==int(Y) else Y
    J=[(b,t,int(s),Y) for t in T.split(',') for s in S.split(',') for b in B.split(',')]
    focusx.onact(world.SP+'md203');__import__('focussim').evindex(world.SP+'md203');__import__('focusdata').load(world.SP+'md203')
    with Pool(int(n),maxtasksperchild=2) as p,open(out,'w') as f:
        for x in p.imap_unordered(one,J,1):f.write(json.dumps(x)+'\n');f.flush()
