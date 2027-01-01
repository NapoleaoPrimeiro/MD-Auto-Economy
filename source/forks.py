"""forks.py : in every focus tree, which focuses of the panel's list can never start because a focus before them is not in the list; and the shortest way to open them"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import focusdata,focussim,focsafe
SP=HERE
def load(root,f):
    T,X=focusdata.load(SP+root);return {t['id']:t for t in T},X,focussim.evindex(SP+root),json.load(open(SP+'data/'+f))
def blocked(X,l):
    done=set();L=[i for i in l if i in X]
    while 1:
        n=[i for i in L if i not in done and all(any(q in done for q in g) for g in X[i]['pre'] if g)]
        if not n:break
        done|=set(n)
    return done,[i for i in L if i not in done]
if __name__=='__main__':
    T,X,E,L=load('md203','foclist.json');mx={}
    for i,x in X.items():
        for j in x['mx']:mx.setdefault(i,set()).add(j);mx.setdefault(j,set()).add(i)
    def bad(i):return bool(focsafe.why(X[i],E,i))
    def way(i,done,seen=()):
        """focuses still needed before i, cheapest first; None = none without a forbidden one"""
        if i in seen:return None
        o=[]
        for g in X[i]['pre']:
            g=[q for q in g if q in X]
            if not g or any(q in done or q in o for q in g):continue
            C=[]
            for q in g:
                if bad(q):continue
                w=way(q,done|set(o),seen+(i,))
                if w is not None:C.append(w+[q])
            if not C:return None
            o+=[z for z in min(C,key=lambda c:sum(float(X[z]['cost'] or 10) for z in c)) if z not in o]
        return o
    tot=0
    for t,l in sorted(L.items()):
        done,b=blocked(X,l)
        if not b:continue
        op=[(i,way(i,done)) for i in b];ok=[(i,w) for i,w in op if w];tot+=len(b)
        print(f"{t}: {len(l)} in the list, {len(b)} blocked, {len(ok)} can be opened")
        ok.sort(key=lambda z:sum(float(X[q]['cost'] or 10) for q in z[1]))
        for i,w in ok[:3]:print('    ',i,'<-',' , '.join(q+('*' if mx.get(q) else '') for q in w))
    print(tot,'blocked in all')
