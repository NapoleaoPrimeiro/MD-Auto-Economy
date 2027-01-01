"""ways.py TREE .. : all short ways (at most 5 allowed focuses) to the blocked economic focuses of the list"""
import sys,json,itertools
from forks import *
T,X,E,L=load('md203','foclist.json');mx={};N=focsafe.NAMES
for i,x in X.items():
    for j in x['mx']:mx.setdefault(i,set()).add(j);mx.setdefault(j,set()).add(i)
def bad(i):return bool(focsafe.why(X[i],E,i)) or i in focsafe.TRAP
def ways(i,done,seen,lim):
    R=[()]
    for g in X[i]['pre']:
        g=[q for q in g if q in X]
        if not g or any(q in done for q in g):continue
        Q=[]
        for q in g:
            if bad(q) or q in seen:continue
            for w in ways(q,done,seen|{i},lim-1) if lim>0 else []:Q.append(w+(q,))
        R=[r+tuple(z for z in q if z not in r) for r in R for q in Q][:60]
    return [r for r in R if len(r)<=lim and not any(mx.get(a,set())&set(r) for a in r)]
def table(t):
    l=L[t];done,b=blocked(X,l);O={}
    for i in b:
        for w in ways(i,done,frozenset(),5):
            for q in w:
                if q not in l:O.setdefault(q,set()).add(i)
    return l,done,b,O
if __name__=='__main__':
    for t in sys.argv[1:]:
        l,done,b,O=table(t);print('##',t,len(l),'blocked',len(b))
        for q in sorted(O,key=lambda q:-len(O[q])):
            print('  ',q,'|',N.get(q,''),'|',X[q]['cost'],('P' if focsafe.party(q) else '')+('V' if focsafe.views(q) else '')+('*' if mx.get(q) else ''),'opens',len(O[q]),'after',[g for g in X[q]['pre']][:3])
