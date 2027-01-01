"""promo2.py IN.jsonl LISTS.. OUT [top=4] [min=3] : the best promoted chains of stage 1 (one game each), and the two best together, for more games"""
import sys,json,math,collections
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=') for a in sys.argv[1:] if '=' in a);IN,LS,OUT=A[0],A[1:-1],A[-1]
import focsafe;N=focsafe.NAMES
L={};B={}
for f in LS:
    for r in map(json.loads,open(f)):
        if r['k']=='base':B[r['tree']]=r
        else:L[(r['tree'],r['k'])]=r
G=collections.defaultdict(dict)
for r in map(json.loads,open(IN)):
    if 'err' in r:print(r['t'],r['k'],r['err'][-120:]);continue
    G[(r['tree'],r['b'],r['s'])][r['k']]=r['Y']
def sc(a,b):
    m=min(len(a),len(b));return sum(100*math.log(a[y]/b[y]) for y in range(3,m))/(m-3)
D=collections.defaultdict(lambda:collections.defaultdict(list))
for (t,b,s),d in G.items():
    if 'base' not in d:continue
    for k,Y in d.items():
        if k!='base':D[t][k].append(sc(Y,d['base']))
R=[];tot=[]
for t,d in sorted(D.items()):
    z=sorted(((sum(v)/len(v),k) for k,v in d.items()),reverse=True);tot+=[a for a,_ in z]
    K=[(a,k) for a,k in z if a>float(O.get('min',3))][:int(O.get('top',4))]
    if not K:continue
    print(f'{t[:26]:26s}',' | '.join(f"{k} {a:+.0f} {L[(t,k)]['why'].split()[0]} {N.get(L[(t,k)]['c'][-1],L[(t,k)]['c'][-1])}" for a,k in K)[:230],f'   worst {z[-1][0]:+.0f}')
    R.append(B[t])
    for a,k in K:R.append(L[(t,k)])
    if len(K)>1:
        c=L[(t,K[0][1])]['c'];c=c+[q for q in L[(t,K[1][1])]['c'] if q not in c];R.append(dict(L[(t,K[0][1])],k=K[0][1]+'+'+K[1][1],c=c,why='both',L=c+[q for q in B[t]['L'] if q not in c]))
open(OUT,'w').write('\n'.join(map(json.dumps,R))+'\n');tot.sort();print(len(R),'lists in',len({r['tree'] for r in R}),'trees; all candidates: mean %+.1f, half below %+.1f'%(sum(tot)/len(tot),tot[len(tot)//2]))
