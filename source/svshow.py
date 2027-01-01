"""svshow.py FILE REF NEW [top=25] : reads survey.py. Growth of NEW against REF by size of the country, the worst cases, and how many weeks something was wrong"""
import sys,json,math,collections
A=[a for a in sys.argv[1:] if '=' not in a];o=dict(a.split('=') for a in sys.argv[1:] if '=' in a);f,ref,new=A[:3];top=int(o.get('top',25));D=collections.defaultdict(dict);E=[]
for l in open(f):
    r=json.loads(l)
    if 'err' in r:E.append((r['m'],r['t'],r['err'][-120:]));continue
    D[r['t']][r['m']]=r
T=[t for t in D if ref in D[t] and new in D[t] and D[t][ref]['Y'] and D[t][new]['Y'] and D[t][ref]['Y'][-1]>0 and D[t][new]['Y'][-1]>0]
lg=lambda t:100*math.log(D[t][new]['Y'][-1]/D[t][ref]['Y'][-1])
print(len(T),'countries, errors',E[:5]);S=sorted(T,key=lambda t:-D[t][ref]['g0'])
for a,b in((0,20),(20,60),(60,120),(120,400)):
    q=S[a:b]
    if q:
        x=[lg(t) for t in q];m=sum(x)/len(x);gm=lambda n:math.exp(sum(math.log(D[t][n]['Y'][-1]/D[t][n]['g0']) for t in q)/len(q))
        print(f'  size rank {a+1}-{a+len(q)}: {ref} x{gm(ref):.2f} {new} x{gm(new):.2f}  difference {m:+.0f} (log %), better in {sum(z>0 for z in x)} of {len(q)}')
K=sorted({k for t in T for k in D[t][new]['c']})
print('weeks per game     '+' '.join(f'{k:>8s}' for k in K))
for n in(ref,new):print(f'{n:18s} '+' '.join(f'{sum(D[t][n]["c"].get(k,0) for t in T)/len(T):8.1f}' for k in K),'| collapses',sum(D[t][n]['bk'].get('collapse',0) for t in T))
print('worst for',new);
for t in sorted(T,key=lg)[:top]:
    r=D[t][new];q=D[t][ref];print(f'{t} {lg(t):+5.0f}  x{q["Y"][-1]/q["g0"]:.2f} -> x{r["Y"][-1]/r["g0"]:.2f} gdp0 {r["g0"]:.0f} | '+' '.join(f'{k}:{q["c"].get(k,0)}/{v}' for k,v in r['c'].items() if v>15 or q['c'].get(k,0)>15)+f' | collapse {q["bk"].get("collapse",0)}/{r["bk"].get("collapse",0)}')
