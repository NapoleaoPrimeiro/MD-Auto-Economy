"""cutall.py OUT TREES|weak N1,N2,.. BUILD:SEED.. [years=15] [p=4] : every list cut after N focuses, in several versions of the mod at once (each is its own luck); show=1 : the steps at which a list loses, mean over the versions"""
import sys,json,os,math,collections;sys.path.insert(0,'.')
import world,focusx,focpol,flist,focsafe
from multiprocessing import Pool
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);OUT,TR,N=A[:3];BS=A[3:];Y=float(O.get('years',15));L=json.load(open(O.get('list','data/foclist.json')));TAG={}
for x in json.load(open('data/treetag.json')):TAG.setdefault(x[1],x[0])
def one(a):
    t,n,b,s=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;focpol.uselist({t:L[t][:n]})
    try:q,y=flist.game(b,TAG[t],s,Y);return dict(t=t,n=n,b=b,s=s,Y=y,nf=q['nf'])
    except Exception as e:return dict(t=t,n=n,b=b,s=s,err=repr(e)[:300])
if __name__=='__main__':
    R=flist.rows(OUT);T=TR.split(',');done={(r['t'],r['n'],r['b'],r['s']) for r in R}
    J=[(t,min(n,len(L[t])),b.split(':')[0],int(b.split(':')[1])) for b in BS for t in T for n in sorted({min(int(n),len(L[t])) for n in N.split(',')})];J=[j for j in J if j not in done]
    if J:
        import warm;warm.warm(focusx.SP+'md203',mods=(focusx.SP+'build/W49/MD_Auto_Economy',))
        with Pool(int(O.get('p',4)),maxtasksperchild=1) as p:
            for r in p.imap_unordered(one,J):open(OUT,'a').write(json.dumps(r)+'\n')
    R=flist.rows(OUT);G=collections.defaultdict(lambda:collections.defaultdict(dict))
    for r in R:G[r['t']][(r['b'],r['s'])][r['n']]=(flist.score(r['Y']),r['nf'])
    for t in T:
        D=G[t];K=sorted(set.intersection(*[set(d) for d in D.values()])) if D else [];o=[];f=[]
        for a,b in zip(K,K[1:]):
            z=[d[b][0]-d[a][0] for d in D.values()];m=sum(z)/len(z);o.append(f'{a}>{b}: {m:+.0f}'+('' if len(z)<2 else f' ({min(z):+.0f}..{max(z):+.0f})'))
            if m<-4 and max(z)<0:f.append((a,b))
        print(f"{t[:22]:22s} {len(L[t]):3d}",'  '.join(o),'  TRAP? '+str([(a,b,[focsafe.NAMES.get(i,i) for i in L[t][a:b]]) for a,b in f])[:330] if f else '')
