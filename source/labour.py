"""labour.py OUT : lists in which the focuses that save workers, with everything they need, come sooner (at the start, after 12 or after 25 focuses)"""
import sys,json;sys.path.insert(0,'.')
import focsafe,focusdata,focussim,trapscan as T
from mkfoc import ok
OK=ok('md203');X=T.X;N=focsafe.NAMES;L=json.load(open('data/foclist.json'));TAG={}
S={'generic_focus':['PHI','MOR','KEN','COL','PAK','HUN','MEX','POR'],'gulf_focus':['UAE','QAT'],'centralasia':['UZB','KAZ','KYR']}
for x in json.load(open('data/treetag.json')):TAG.setdefault(x[1],x[0])
def save(i):
    d=0
    for s,n,z in T.walk(X[i]['rw'] if isinstance(X[i]['rw'],list) else [],[]):
        for m,w in ({n[4:]:z} if n[:4]=='var ' else T.ID.get(n,{})).items():
            k=next((v for e,v in(('buildings_worker_requirement_modifier',1),('offices_worker_requirement_modifier',.5),('civ_facs_worker_requirement_modifier',.3),('agriculture_district_worker_requirement_modifier',.2)) if m.endswith(e)),0)
            if not(z and n[:4]!='var '):d+=s*w*k
    return d
def chain(i,l,st=()):
    """the focus and what it needs, in order; listed ones first, otherwise allowed ones"""
    if i in st or len(st)>8:return None
    o=[]
    for g in X[i]['pre']:
        g=[q for q in g if q]
        if not g:continue
        c=[z for z in (chain(q,l,st+(i,)) for q in g if q in X and OK(q)) if z is not None]
        if not c:return None
        b=min(c,key=lambda z:(sum(q not in l for q in z),sum(X[q]['cost'] for q in z)));o+=[q for q in b if q not in o]
    return o+[i]
if __name__=='__main__':
    R=[]
    for t,l in sorted(L.items()):
        if t not in TAG:continue
        z=sorted([(round(save(i),3),l.index(i),i) for i in l if i in X and save(i)<=-.03])
        if not z:continue
        print(f'{t[:20]:20s}',' | '.join(f'{N.get(i,i)} {s} at {p+1}' for s,p,i in z)[:200])
        for n,pos in(('a',0),('b',12),('c',25)):
            o=list(l)
            for s,p,i in sorted(z,reverse=True):
                c=chain(i,set(l))
                if not c or p<=pos:continue
                h=o[:pos];c=[q for q in c if q not in h];o=h+c+[q for q in o[pos:] if q not in c]
            if o!=l:R+=[dict(t=u,k=n,tree=t,L=o) for u in S.get(t,[TAG[t]])]
        R+=[dict(t=u,k='base',tree=t,L=l) for u in S.get(t,[TAG[t]])]
    open(sys.argv[1],'w').write('\n'.join(map(json.dumps,R))+'\n');print(len(R),'lists')
