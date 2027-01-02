"""how many years before the war should the goal change? every number compared with army from the first day (=1), median over the games"""
import json,collections,statistics as S,sys
f=sys.argv[1] if len(sys.argv)>1 else 'data/wl.jsonl';base=float(sys.argv[2]) if len(sys.argv)>2 else 0
R=[json.loads(l) for l in open(f)];print('games',len(R),'errors',sum('err' in r for r in R),'collapses',[(r['t'],r['s'],r['k']) for r in R if r.get('bk',{}).get('collapse')])
G=collections.defaultdict(dict)
for r in R:
    if 'Y' in r:G[r['t'],r['s']][r['k']]=r['Y']
med=lambda L:S.median(L) if L else float('nan')
def at(Y,w):return Y[w-1]          # state at the end of year w
for war in(8,10,12):
    print(f'war after {war} years: lead | GDP at the war | weapons a week at the war | weapons made in 3 years of war | stock + 3 years | worst country (3 years of war)')
    for k in sorted({k for K in G.values() for k in K}):
        if k>=war and k!=99:continue
        a=[];b=[];c=[];d=[]
        for g,K in G.items():
            if k not in K or base not in K:continue
            Y,Z=K[k],K[base];e=min(war+3,len(Y));w=lambda Q:Q[war-1][1]*Q[war-1][2]
            a.append(Y[war-1][0]/Z[war-1][0]);b.append(w(Y)/max(w(Z),.1));c.append((Y[e-1][3]-Y[war-1][3])/max(Z[e-1][3]-Z[war-1][3],.1));d.append(Y[e-1][3]/max(Z[e-1][3],.1))
        print(f"   {war-k if k!=99 else 'never':>5} | {med(a):5.2f} | {med(b):5.2f} | {med(c):5.2f} | {med(d):5.2f} | {min(c):.2f}  ({len(a)} games)")
