"""koall.py FILES A,B,C.. [base=E5] : collapses, bankruptcies and growth per country for several versions, and each version against the base (same country and seed)"""
import json,math,sys
O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);A=[a for a in sys.argv[1:] if '=' not in a];F=A[0].split(',');M=A[1].split(',');B=O.get('base',M[0]);Y=int(O.get('y',10));R={};T=[]
for f in F:
    for l in open('data/'+f+'.jsonl'):
        r=json.loads(l)
        if 'err' in r or len(r['Y'])<=Y:continue
        R[r['m'],r['t'],r['s']]=r
        if r['t'] not in T:T.append(r['t'])
K={(t,s) for m,t,s in R if m==B};L=[m for m in M if any(k[0]==m for k in R)]
bk=lambda r,k:r['bk'].get(k,0)
if not O.get('short'):
    for t in T:
        o=f'{t:4}'
        for m in L:
            Q=[R[m,t,s] for s in {k[2] for k in R if k[1]==t} if (m,t,s) in R]
            if Q:o+=f" {m} {sum(r['Y'][Y][0]/r['Y'][0][0] for r in Q)/len(Q):5.1f}x c{sum(bk(r,'collapse') for r in Q)} d{sum(bk(r,'defaults') for r in Q)}|".ljust(20)
        print(o)
for m in L:
    P=[(R[B,t,s],R[m,t,s]) for t,s in sorted(K) if (m,t,s) in R]
    if not P:continue
    f=lambda y:[100*math.log(b['Y'][y][0]/a['Y'][y][0]) for a,b in P]
    def ms(d):
        q=sum(d)/len(d);return f'{q:+6.1f} ±{(sum((x-q)**2 for x in d)/len(d)/max(len(d)-1,1))**.5:4.1f}'
    Q=[b for a,b in P]
    print(f"{m:6} {len(P)} games: collapsed {sum(bk(r,'collapse')>0 for r in Q):2} (times {sum(bk(r,'collapse') for r in Q):2}) bankrupt {sum(bk(r,'defaults')>0 for r in Q):2} either {sum(bk(r,'defaults')+bk(r,'collapse')>0 for r in Q):2} warned {sum(bk(r,'started')>0 for r in Q):2} days {sum(bk(r,'days') for r in Q):5} | y5 {ms(f(5))} % | y10 {ms(f(10)) if Y>=10 else ''} %")
