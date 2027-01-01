"""promo.py OUT : stage 1 lists: in every tree of a single country a chain of focuses that now stands late is moved to the front.
Candidates: focuses whose early completion went with good results in the games with random orders (early.py), and the ones with the most worth for their cost"""
import sys,json,collections;sys.path.insert(0,'.')
import focsafe,focusdata,early
from labour import chain
_,X=focusdata.load(focsafe.SP+'md203');N=focsafe.NAMES;L=json.load(open('data/foclist.json'));TAG={};C=collections.Counter()
for x in json.load(open('data/treetag.json')):TAG.setdefault(x[1],x[0]);C[x[1]]+=1
V=json.load(open('data/fill1_V.json'));O=early.table();R=[];n=0
def cost(c):return sum(X[q]['cost'] for q in c)
for t,l in sorted(L.items()):
    if t not in TAG or C[t]>1:continue
    o=O.get(t,{});v=V.get(t,{});v=v.get('V',v) if isinstance(v,dict) else {};S=set(l);K=[];seen=[]
    def add(i,why):
        c=chain(i,S)
        if not c or l.index(i)<8 or cost(c)>100:return False
        c=[q for q in c if q in X];s=frozenset(c)
        if any(len(s&z)>=.6*len(s|z) for z in seen):return False
        seen.append(s);K.append((why,c));return True
    k=0
    for c,i in sorted(((c,i) for i,(c,m) in o.items() if i in S and c>=.35),reverse=True):
        if k<6 and add(i,f'early {c:+.2f}'):k+=1
    k=0
    for w,i in sorted(((v.get(i,0)/max(X[i]['cost'],1),i) for i in l if i in X),reverse=True):
        if k<3 and w>0 and add(i,f'worth {w:.2f}'):k+=1
    if t=='japan_focus':
        seen.clear();c=['JAP_glorious_decade','JAP_cash_transfers_households','JAP_active_public_investment'];K.append(('key',c))
    R.append(dict(t=TAG[t],k='base',tree=t,L=l))
    for j,(why,c) in enumerate(K):R.append(dict(t=TAG[t],k=f'p{j}',tree=t,L=c+[q for q in l if q not in c],why=why,c=c));n+=1
open(sys.argv[1],'w').write('\n'.join(map(json.dumps,R))+'\n');print(len(R),'lists',n,'candidates')
for r in R:
    if r['tree'] in('japan_focus','germany_focus','BRA_focus_tree','poland_focus') and r['k']!='base':print(r['t'],r['k'],r['why'],[N.get(q,q) for q in r['c']][-4:],len(r['c']))
