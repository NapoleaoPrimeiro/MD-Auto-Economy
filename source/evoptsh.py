"""evoptsh.py FILE.. [min=6] [at=3] : reads evopt.py. Mean difference of every answer to the mean of all answers of the same moment, in % of GDP after 1, 2, 3, 4 years (at = which year sorts)"""
import sys,json,collections,re,glob
O={k:v for k,v in (a.split('=',1) for a in sys.argv[1:] if '=' in a)};M=int(O.get('min',6));AT=int(O.get('at',3))
L={}
for f in glob.glob('md203/localisation/english/**/*.yml',recursive=True):
    for m in re.finditer(r'^\s*([\w.\-]+):\d*\s*"(.*)"',open(f,encoding='utf-8-sig',errors='ignore').read(),re.M):L[m[1]]=m[2]
import focussim,focusx
E=focussim.evindex(focusx.SP+'md203');G=collections.defaultdict(lambda:collections.defaultdict(list))
for f in sys.argv[1:]:
    if '=' in f:continue
    for l in open(f):
        r=json.loads(l)
        if r['ok'] and len(r['g'])>=4:G[r['i']][(r['t'],r['s'],r['q'])].append(r)
W=[]
for i,Q in G.items():
    D=collections.defaultdict(list);P=collections.defaultdict(list);C=collections.defaultdict(list)
    for q,R in Q.items():
        K=sorted({r['k'] for r in R})
        if len(K)<2:continue
        m=lambda k,f:sum(f(r) for r in R if r['k']==k)/max(1,sum(r['k']==k for r in R))
        for y in range(4):
            a={k:m(k,lambda r:r['g'][y]) for k in K};z=sum(a.values())/len(a)
            for k in K:D[k,y].append(a[k]-z)
        for k in K:P[k].append(m(k,lambda r:r['pp']));C[k].append(m(k,lambda r:r['co']))
    n=max((len(v) for v in D.values()),default=0)
    if n>=M:W.append((max(sum(D[k,AT])/len(D[k,AT]) for k,y in D if y==AT and len(D[k,AT])>=M/2) if any(len(D[k,AT])>=M/2 for k,y in D if y==AT) else 0,i,n,D,P,C))
def se(x):
    m=sum(x)/len(x);return (sum((q-m)**2 for q in x)/max(1,len(x)-1)/len(x))**.5
for _,i,n,D,P,C in sorted(W,key=lambda q:-q[0]):
    print(f'{i} ({n}) {L.get(i+".t","")[:60]}')
    op=E[i][1] if i in E else []
    for k in sorted({k for k,_ in D}):
        x=[D[k,y] for y in range(4)];nm=next((z for a,_,z in op[k] if a=='name'),'?') if k<len(op) else '?'
        if isinstance(nm,list):nm='?'
        print(f'   {k}: '+' '.join(f'{sum(q)/len(q):+5.1f}' for q in x)+f' ±{se(x[3]):.1f} (n {len(x[0])}) pp {sum(P[k])/len(P[k]):5.0f} collapses {sum(C[k])/len(C[k]):.2f} | {L.get(nm,nm)[:90]}')
