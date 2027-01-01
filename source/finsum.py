"""finsum.py FILE [years=5,10] : one table for the final comparison; the first way of playing is the reference"""
import sys,json,math,collections
f=sys.argv[1];Y=[int(x) for x in next((a[6:] for a in sys.argv if a.startswith('years=')),'5,10').split(',')]
R=[json.loads(l) for l in open(f)];bad=[(r['m'],r['t'],r['err'][-120:]) for r in R if 'err' in r];R=[r for r in R if 'err' not in r]
M=[m for m in('v10','v11','v12b','v12') if any(r['m']==m for r in R)]
G=collections.defaultdict(dict)
for r in R:G[r['t'],r['s']][r['m']]=r
K=[k for k,v in G.items() if all(m in v for m in M)]
print(len(R),'games,',len(K),'complete sets, errors',len(bad),bad[:3])
g=lambda L:math.exp(sum(map(math.log,L))/len(L))
med=lambda L:sorted(L)[len(L)//2]
for m in M:
    o=[]
    for y in Y:
        L=[G[k][m]['Y'][y][0]/G[k][m]['Y'][0][0] for k in K if len(G[k][m]['Y'])>y];o.append(f'{y}y x{g(L):.2f} (median {med(L):.2f})')
    last=[G[k][m] for k in K];rev=sum(1 for r in last if r['pr'].get('revolts'));bk=sum(1 for r in last if (r.get('bk') or {}).get('collapse'))
    e=[r['Y'][-1] for r in last];print(m,' '.join(o),'| revolt in',rev,'collapse in',bk,'of',len(K),'| at the end: debt',round(100*med([x[1] for x in e])),'% interest',med([x[2] for x in e]),'stability',med([x[5] for x in e]),'dry days a year',round(sum(x[4] for x in e)/len(e)/max(Y),1))
a=M[0]
for m in M[1:]:
    for y in Y:
        Q=sorted((math.log(G[k][m]['Y'][y][0]/G[k][m]['Y'][0][0]/(G[k][a]['Y'][y][0]/G[k][a]['Y'][0][0])),k[0]) for k in K if len(G[k][m]['Y'])>y and len(G[k][a]['Y'])>y)
        n=len(Q);mean=sum(q for q,_ in Q)/n;se=(sum((q-mean)**2 for q,_ in Q)/max(n-1,1)/n)**.5
        print(f'{m} against {a}, year {y}: x{math.exp(mean):.2f} (+-{100*se:.0f}%)  better in {sum(q>0 for q,_ in Q)} of {n}  worst',[(t,round(math.exp(q),2)) for q,t in Q[:8]],'best',[(t,round(math.exp(q),1)) for q,t in Q[-5:]])
