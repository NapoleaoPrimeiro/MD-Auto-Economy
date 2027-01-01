"""treetag.py : which focus tree every country of the start uses -> data/treetag.json"""
import sys,json;sys.path.insert(0,'.')
import world,focusx,run10
from multiprocessing import Pool
ROOT=sys.argv[1] if len(sys.argv)>1 else 'md203'
def one(t):
    try:
        sys.modules['__main__'].Data=world.Data;W=run10.World(run10.SP+ROOT,t);F=focusx.FX(W,'none',lambda W:None,events=False);v=W.main.v
        return t,F.tree['id'],round(v['gdp_total'],2),len(F.X)
    except Exception as e:return t,None,0,str(e)[:80]
if __name__=='__main__':
    import warm;warm.warm(world.SP+ROOT);T=open('all231.txt').read().replace('\n','').replace(' ','').split(',')
    with Pool(1,maxtasksperchild=8) as p:R=list(p.imap_unordered(one,T))
    json.dump(R,open('data/treetag.json' if ROOT=='md203' else f'data/treetag_{ROOT}.json','w'))
    import collections
    D=collections.defaultdict(list)
    for t,x,g,n in R:D[x].append((g,t))
    for x,L in sorted(D.items(),key=lambda z:-len(z[1])):print(x,len(L),[t for g,t in sorted(L,reverse=True)[:9]])
