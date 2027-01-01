"""early.py : from the games with random orders (data/fs1.jsonl): for every focus how the result goes with doing it early; rank correlation in each tree"""
import json,collections,flist,focsafe
import numpy as np
def rank(a):
    a=np.array(a,float);o=a.argsort();r=np.empty(len(a));r[o]=np.arange(len(a));
    for v in set(a.tolist()):r[a==v]=r[a==v].mean()
    return r
def table(f='data/fs1.jsonl',end=2015.0):
    G=collections.defaultdict(list)
    for r in flist.rows(f):
        if 'Y' in r and len(r['Y'])>5:G[r['tree']].append(r)
    O={}
    for t,R in G.items():
        T=collections.defaultdict(list)
        # several countries share a tree: compare only inside a country
        for r in R:T[r['t']].append(r)
        D=collections.defaultdict(lambda:[[],[]])
        for c,Q in T.items():
            if len(Q)<6:continue
            s=rank([flist.score(r['Y']) for r in Q]);s=(s-s.mean())/(len(Q)-1);F=[{i:d for d,i in r['F']} for r in Q];I=set().union(*F)
            for i in I:
                d=rank([-f.get(i,end) for f in F]);d=(d-d.mean())/(len(Q)-1);D[i][0]+=list(d);D[i][1]+=list(s)
        o={}
        for i,(a,b) in D.items():
            a=np.array(a);b=np.array(b)
            if a.std()>0 and b.std()>0:o[i]=(float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())),len(a))
        O[t]=o
    return O
if __name__=='__main__':
    O=table();N=focsafe.NAMES;L=json.load(open('data/foclist.json'))
    for t in('japan_focus','BRA_focus_tree','generic_focus','germany_focus'):
        l=L[t];z=sorted(((c,n,i) for i,(c,n) in O[t].items() if i in l),reverse=True);print(t,len(z));print('  early is good:',' | '.join(f'{N.get(i,i)} {c:+.2f} at {l.index(i)+1}' for c,n,i in z[:12]));print('  early is bad:',' | '.join(f'{N.get(i,i)} {c:+.2f} at {l.index(i)+1}' for c,n,i in z[-8:]))
    print({i:O['japan_focus'].get(i) for i in('JAP_glorious_decade','JAP_declaration_price_target','JAP_cash_transfers_households','JAP_active_public_investment')})
