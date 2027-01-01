"""openers.py TREE ... : the focuses that stand before the blocked economic ones, with name, politics mark and what they give"""
import sys,json
from forks import *
T,X,E,L=load('md203','foclist.json');mx={}
for i,x in X.items():
    for j in x['mx']:mx.setdefault(i,set()).add(j);mx.setdefault(j,set()).add(i)
N=focsafe.NAMES
def eff(b,o,d=0):
    for a,_,z in b or ():
        if a in focsafe.QUIET:continue
        if isinstance(z,list) and a in('hidden_effect','if','else','else_if','random_list') or isinstance(z,list) and d<1 and a and a.startswith(('every','random')):eff(z,o,d+1)
        elif isinstance(z,list):
            o.append(a+'{'+' '.join(f'{k}={v}' if not isinstance(v,list) else str(k) for k,_,v in z[:4])+'}')
        else:o.append(f'{a}={z}')
    return o
for t in sys.argv[1:]:
    l=L[t];done,b=blocked(X,l);print('\n##',t,len(l),'list,',len(b),'blocked:',', '.join(N.get(i,i) for i in b))
    F=set();front=list(b)
    while front:
        i=front.pop()
        for g in X[i]['pre']:
            if any(q in done for q in g):continue
            for q in g:
                if q in X and q not in F:F.add(q);front.append(q)
    for i in X:
        if i not in F or i in b:continue
        w=focsafe.why(X[i],E,i);f=('P' if focsafe.party(i) else '')+('V' if focsafe.views(i) else '')+('*' if mx.get(i) else '')
        print(f"  {i} [{N.get(i,'')}] {X[i]['cost']} {f} {'NEVER '+','.join(sorted(w)) if w else ''} pre={X[i]['pre']} :: {' ; '.join(eff(X[i]['rw'],[]) )[:200]}")
