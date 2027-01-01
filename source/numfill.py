"""numfill.py [write] : the numbers of the final comparison for the readme (data/numbers.json) and the table for the release text"""
import sys,json,math,collections
V=('v11','v12b','v12','v12a')
def load(f):
    G=collections.defaultdict(dict)
    for l in open(f):
        r=json.loads(l)
        if 'err' not in r:G[r['t'],r['s']][r['m']]=r
    return {k:v for k,v in G.items() if all(m in v for m in V)}
g=lambda L:math.exp(sum(map(math.log,L))/len(L))
med=lambda L:sorted(L)[len(L)//2]
x=lambda G,m,y:g([r[m]['Y'][y][0]/r[m]['Y'][0][0] for r in G.values()])
gr=lambda r,m,y:r[m]['Y'][y][0]/r[m]['Y'][0][0]
win=lambda G,m,y:sum(gr(r,m,y)>gr(r,'v11',y) for r in G.values())
col=lambda G,m:sum(bool((r[m].get('bk') or {}).get('collapse')) for r in G.values())
dfl=lambda G,m:sum(bool((r[m].get('bk') or {}).get('defaults')) for r in G.values())
rev=lambda G,m:sum(bool(r[m]['pr'].get('revolts')) for r in G.values())
debt=lambda G,m:round(100*med([r[m]['Y'][-1][1] for r in G.values()]))
cn=lambda k:f"{k or 'no'} {'country' if k==1 else 'countries'}"
def row(n,f):return f'| {n} | '+' | '.join(f(m) for m in V)+' |'
def table():
    A=load('data/fz203.jsonl');B=load('data/fz21.jsonl');C=load('data/fz20.jsonl');a,c=len(A),len(C);q=lambda G,y:lambda m:f'{x(G,m,y):.1f} times'
    o=['| | 1.1 | 1.2 balanced | 1.2 fastest growth | 1.2 army |','|---|---|---|---|---|',row(f'GDP after 5 years ({a} countries)',q(A,5)),row('GDP after 10 years',q(A,10)),
       row('Countries with more GDP than with 1.1 after 10 years',lambda m:'' if m=='v11' else f'{win(A,m,10)} of {a}'),
       row('Financial collapse within 10 years',lambda m:cn(col(A,m))),row('Bankruptcy by choice within 10 years',lambda m:cn(dfl(A,m))),row('A revolt within 10 years',lambda m:cn(rev(A,m))),row('Debt after 10 years (the country in the middle)',lambda m:f'{debt(A,m)}% of GDP'),
       row(f"GDP after 20 years ({c} countries)",q(C,20)),row('Countries with more GDP than with 1.1 after 20 years',lambda m:'' if m=='v11' else f'{win(C,m,20)} of {c}'),row(f"GDP after 10 years with the files of 2.1 ({len({t for t,_ in B})} countries, two games each)",q(B,10))]
    return '\n'.join(o)
def numbers():
    A=load('data/fz203.jsonl');B=[json.loads(l) for l in open('data/fz203b.jsonl')];R=[r for f in A.values() for r in f.values()]+B;up=lambda m:x(A,m,10)
    Q=[r for r in R if r['m']=='v12'];c=sorted({r['t'] for r in Q if r['bk'].get('collapse')});n=sum(bool(r['bk'].get('collapse')) for r in Q)
    return {'TABLE_GROW':f"About **{up('v12'):.0f} times** the GDP of the year 2000 after ten years ({up('v12')/up('v11'):.1f} times what version 1.1 reached).",'TABLE_BAL':f"About {up('v12b'):.0f} times the GDP of the year 2000 after ten years ({100*(up('v12b')/up('v11')-1):.0f}% more than version 1.1).",
            'TABLE_ARMY':f"about {up('v12a'):.0f} times the GDP of the year 2000 after ten years.",'COLL_GROW':f'in {n} of {len(Q)} games within ten years'}
if __name__=='__main__':
    print(table());n=numbers();print(n)
    if 'write' in sys.argv:json.dump(n,open('data/numbers.json','w'));open('data/results_table.md','w').write(table()+'\n')
