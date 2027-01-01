"""fpipe.py top OUT N IN.. [root=md]   : from search results (flist.py search) the N best different orders of every country, without unsuitable focuses; a second list of the same country must differ in the first 30 focuses
   fpipe.py join OUT IN..    : several list files into one, same order only once per country"""
import sys,json,collections,math;sys.path.insert(0,'.')
import flist
def clean():
    import focusdata,focsafe,focussim
    root=flist.SP+flist.O.get('root','md203');_,X=focusdata.load(root);E=focussim.evindex(root);C={}
    def ok(i):
        if i not in C:C[i]=i in X and not focsafe.why(X[i],E,i)
        return C[i]
    return ok
if __name__=='__main__':
    if sys.argv[1]=='top':
        out,N=sys.argv[2],int(sys.argv[3]);ok=clean();D=collections.defaultdict(list)
        for f in [a for a in sys.argv[4:] if '=' not in a]:
            for r in flist.rows(f):D[r['t']].append((flist.score(r['Y']),r))
        o=[]
        for t,L in D.items():
            L.sort(key=lambda q:-q[0]);m=sum(q[0] for q in L)/len(L);sd=(sum((q[0]-m)**2 for q in L)/max(1,len(L)-1))**.5;S=[]
            for v,r in L:
                l=[q for _,q in r['F'] if ok(q)]
                if len(S)<N and all(l[:30]!=q for q in S):S.append(l[:30]);o.append(dict(t=t,k=f"{t}s{r['i']}",tree=r['tree'],v=round(v-m,1),sd=round(sd,1),n=len(L),L=l))
        open(out,'w').write('\n'.join(map(json.dumps,o))+'\n');print(len(o),'lists',len(D),'countries; best over average %.1f %%, spread %.1f %%'%(sum(max(x['v'] for x in o if x['t']==t) for t in D)/len(D),sum(next(x['sd'] for x in o if x['t']==t) for t in D)/len(D)))
    elif sys.argv[1]=='mean':
        # mean OUT NAME TREE IN.. : a middle order for a tree that many countries use: every focus at its average place (missing = at the end), only focuses that at least a quarter of the lists have
        out,name,tree=sys.argv[2:5];L=[x for f in sys.argv[5:] for x in flist.rows(f) if x['tree']==tree and x['L']];n=len(L);P=collections.defaultdict(list)
        for x in L:
            for i in {i for y in L for i in y['L']}:P[i].append(x['L'].index(i) if i in x['L'] else len(x['L'])+10)
        c=collections.Counter(i for x in L for i in set(x['L']));l=sorted((i for i in P if c[i]>=n/4),key=lambda i:sum(P[i])/n)
        open(out,'a').write(json.dumps(dict(t=L[0]['t'],k=name,tree=tree,v=0,L=l))+'\n');print(n,'lists',len(l),'focuses',l[:12])
    else:
        o=[];S=set()
        for f in sys.argv[3:]:
            for x in flist.rows(f):
                k=(x['t'],tuple(x['L'][:30]))
                if k not in S:S.add(k);x['k']=str(x['k']);o.append(x)
        open(sys.argv[2],'w').write('\n'.join(map(json.dumps,o))+'\n');print(len(o),'lists')
