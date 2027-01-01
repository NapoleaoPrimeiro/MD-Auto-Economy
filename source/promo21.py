"""promo21.py OUT : the same candidates as promo.py for the trees with their own list in Millennium Dawn 2.1"""
import sys,json,collections;sys.path.insert(0,'.')
import focsafe,focusdata,early,labour
_,X=focusdata.load(focsafe.SP+'md');labour.X=X
from mkfoc import ok
labour.OK=ok('md');chain=labour.chain
N=focsafe.NAMES;L=json.load(open('data/foclist21.json'));TAG={x[1]:x[0] for x in reversed(json.load(open('data/treetag_md.json')))}
V=json.load(open('data/fill21_V.json'));O=early.table('data/fs21.jsonl');R=[];n=0
for t,l in sorted(L.items()):
    if t not in TAG:print('no country',t);continue
    o=O.get(t,{});v={i:w for i,w in ((V.get(t) or [{}])[0].get('V') or {}).items() if w is not None};S=set(l);seen=[];K=[]
    def add(i,why):
        c=chain(i,S)
        if not c or l.index(i)<8:return False
        c=[q for q in c if q in X];s=frozenset(c)
        if sum(X[q]['cost'] for q in c)>100 or any(len(s&z)>=.6*len(s|z) for z in seen):return False
        seen.append(s);K.append((why,c));return True
    k=0
    for c,i in sorted(((c,i) for i,(c,m) in o.items() if i in S and c>=.35),reverse=True):
        if k<6 and add(i,f'early {c:+.2f}'):k+=1
    Q=[]
    for i in l:
        c=chain(i,S) if i in X else None
        if c:
            c=[q for q in c if q in X];Q.append((sum(v.get(q,0) for q in c)/max(sum(X[q]['cost'] for q in c),2),i))
    k=0
    for w,i in sorted(Q,reverse=True):
        if k<4 and w>0 and add(i,f'worth {w:.3f}'):k+=1
    if t=='BRA_focus_tree':
        o2=[]
        for i in('BRA_crippled_currency','BRA_nossa_economia','BRA_pay_back_the_imf'):o2+=[q for q in (chain(i,S) or [i]) if q not in o2]
        K.append(('key',o2))
    R.append(dict(t=TAG[t],k='base',tree=t,L=l))
    for j,(why,c) in enumerate(K):R.append(dict(t=TAG[t],k=f'p{j}',tree=t,L=c+[q for q in l if q not in c],why=why,c=c));n+=1
open(sys.argv[1],'w').write('\n'.join(map(json.dumps,R))+'\n');print(len(R),'lists',n,'candidates')
