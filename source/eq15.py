import json,collections
R=[json.loads(l) for l in open('data/eq15.jsonl')];G=collections.defaultdict(dict)
for r in R:G[r['t'],r['s']][r['m']]=r
bad=[];n=0
for g,K in G.items():
    for a,b in(('oB','nB'),('oG','nG'),('oA','nA')):
        if a in K and b in K:
            n+=1
            if K[a].get('Y')!=K[b].get('Y') or K[a].get('bk')!=K[b].get('bk') or K[a].get('pr')!=K[b].get('pr'):bad.append((g,a))
print('games',len(R),'without result',sum('Y' not in r for r in R),'pairs',n,'different',len(bad),bad[:5])

expected={(t,971) for t in open('data/TM.txt').read().strip().split(',')}
assert G.keys()==expected and len(R)==6*len(expected) and n==3*len(expected)
assert all(len(r.get('Y',[]))==5 and not r.get('bad') for r in R)
