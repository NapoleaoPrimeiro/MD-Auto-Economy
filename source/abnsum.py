"""abnsum.py FILE A B [C D ..] : per country, B against A at the end: GDP, debt, bankruptcies"""
import json,sys,math,collections,statistics as S
R=[json.loads(l) for l in open(sys.argv[1])];P=sys.argv[2:]
for a,b in zip(P[::2],P[1::2]):
    D={(r['m'],r['t'],r['s']):r for r in R};Z=collections.defaultdict(list);e=0
    for (m,t,s),r in D.items():
        if m!=b or (a,t,s) not in D:continue
        o=D[a,t,s]
        if 'err' in r or 'err' in o:e+=1;print('ERR',t,s,(r.get('err') or o.get('err'))[-200:]);continue
        n=min(len(r['Y']),len(o['Y']))-1;Z[t].append((100*math.log(r['Y'][n][0]/o['Y'][n][0]),100*(r['Y'][n][1]-o['Y'][n][1]),bool(r['bk'])-bool(o['bk'])))
    print(a,'->',b,'errors',e);L=sorted(((S.mean(x[0] for x in z),t,z) for t,z in Z.items()))
    print(' '.join(f"{t}{m:+.1f}%(d{S.mean(x[1] for x in z):+.0f}{' WARN%+d'%sum(x[2] for x in z) if any(x[2] for x in z) else ''})" for m,t,z in L))
    A=[x[0] for z in Z.values() for x in z]
    if A:print('mean',round(S.mean(A),2),'middle',round(S.median(A),2),'games',len(A),'up',sum(x>0 for x in A),'equal',sum(x==0 for x in A),'debt',round(S.mean(x[1] for z in Z.values() for x in z),1),'collapse warnings or defaults',sum(x[2] for z in Z.values() for x in z))
