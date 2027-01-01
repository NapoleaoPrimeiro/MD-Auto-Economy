"""vallist.py V.json OUT.json [root=md203] : a focus list for every tree made only from the worth of every focus (fill.py keeps them in ..._V.json), best path per day first"""
import sys,json,collections
import fill,focusx,focsafe,focusdata,focussim
A=[a for a in sys.argv[1:] if '=' not in a];ROOT=fill.ROOT;_,FXD=focusdata.load(focusx.SP+ROOT);E=focussim.evindex(focusx.SP+ROOT);C={}
def safe(i):
    if i not in C:C[i]=i in FXD and not focsafe.why(FXD[i],E,i)
    return C[i]
def ok(i):return safe(i)   # openers of every kind are allowed when their branch pays; names are read by hand afterwards
def worths(L):
    V=collections.defaultdict(list)
    for r in L:
        for i,z in r['V'].items():
            if z is not None:V[i].append(z)
    return {i:sum(z)/len(z) for i,z in V.items()},{i:(c,g) for i,(c,g) in L[0]['X'].items()}
if __name__=='__main__':
    R={}
    for t,L in sorted(json.load(open(A[0])).items()):
        V,X=worths(L);R[t]=[i for i,_ in fill.order(V,X,[],ok,lambda i:False)]
    json.dump(R,open(A[1],'w'));print(len(R),'trees',sum(map(len,R.values())),'focuses')
