"""grp.py REF FILES.. [years=1,2,5,10] [b=0,3,6,10,20,40,80] : log-% of every way of playing against REF, by size of the economy at the start; files with the same names are put together"""
import sys,json,math,collections
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv if '=' in a);ref=A[0];Y=[int(x) for x in O.get('years','1,2,5,10').split(',')];B=[float(x) for x in O.get('b','0,3,6,10,20,40').split(',')]+[1e9]
G=collections.defaultdict(dict)
for f in A[1:]:
    for l in open(f):
        r=json.loads(l)
        if 'err' in r:print('ERR',r['m'],r['t'],r['err'][-100:]);continue
        G[f if O.get('sep') else '',r['t'],r['s']][r['m']]=r
M=[];[M.append(m) for g in G.values() for m in g if m not in M and m!=ref]
def show(K,name):
    if not K:return
    o=[]
    for m in M:
        Q=[k for k in K if m in G[k] and ref in G[k]]
        if not Q:continue
        z=[]
        for y in Y:
            q=[100*math.log(G[k][m]['Y'][y][0]/G[k][ref]['Y'][y][0]) for k in Q if len(G[k][m]['Y'])>y and len(G[k][ref]['Y'])>y];a=sum(q)/len(q);z.append((a,(sum((x-a)**2 for x in q)/max(len(q)-1,1)/len(q))**.5))
        c=sum(1 for k in Q if (G[k][m].get('bk') or {}).get('collapse'));o.append(f'{m}: '+'/'.join('%+.0f'%a for a,_ in z)+f' ±{z[-1][1]:.0f} c{c}')
    c=sum(1 for k in K if ref in G[k] and (G[k][ref].get('bk') or {}).get('collapse'));print(f'{name} n={len(K)} {ref} c{c} |','  '.join(o))
for a,b in zip(B,B[1:]):show([k for k in G if ref in G[k] and a<=G[k][ref]['Y'][0][0]<b],f'GDP {a:g}-{b:g}')
show([k for k in G if ref in G[k]],'all')
