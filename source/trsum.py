"""trsum.py REF FILES.. [years=3,5,8,10] [only=TAGS] : all versions of several cmp4 files against REF (log %, mean, error, trimmed), with collapses and own bankruptcies per game"""
import json,sys,math,collections
A=[a for a in sys.argv[1:] if '=' not in a];ref,*F=A;ys=[int(y) for y in next((a[6:] for a in sys.argv if a.startswith('years=')),'3,5,8,10').split(',')];O=next((a[5:].split(',') for a in sys.argv if a.startswith('only=')),None)
G=collections.defaultdict(dict);E=collections.Counter()
for f in F:
    for l in open(f):
        r=json.loads(l)
        if 'err' in r:E[r['m'],r['t'],r['err'][-120:]]+=1;continue
        if O is None or r['t'] in O:G[r['m']][r['t'],r['s']]=r
if E:print(sum(E.values()),'errors',list(E)[:3])
a=G[ref]
def g(r,y):return 100*math.log(r['Y'][y][0]/r['Y'][0][0])
for m,d in G.items():
    K=[k for k in d if k in a]
    if not K:continue
    o=[]
    for y in ys:
        D=collections.defaultdict(list)
        for k in K:
            if len(d[k]['Y'])>y and len(a[k]['Y'])>y:D[k[0]].append(g(d[k],y)-g(a[k],y))
        v=sorted(sum(x)/len(x) for x in D.values());n=len(v)
        if n<2:continue
        me=sum(v)/n;se=(sum((x-me)**2 for x in v)/(n-1)/n)**.5;w=v[n//8:n-n//8];o.append(f'y{y} {me:+6.1f} ±{se:4.1f} (trim {sum(w)/len(w):+5.1f}, {sum(x>.5 for x in v)} up {sum(x<-.5 for x in v)} down)')
    c=sum(d[k]['bk'].get('collapse',0) for k in K)/len(K);b=sum(d[k]['bk'].get('defaults',0) for k in K)/len(K);w=sum(1 for k in K if d[k]['bk'].get('collapse',0))
    q=lambda n:sum((d[k].get('pr') or {}).get(n,0) for k in K);z=f' | revolts {q("revolts")} in {sum(1 for k in K if (d[k].get("pr") or {}).get("revolts"))} games, {q("revolt days")/7/len(K):.0f} weeks each, civil wars {q("civil wars")}, burnt {q("fires lost")+q("fires paid")}' if any(d[k].get('pr') for k in K) else ''
    print(m.ljust(5),f'{len(K):3d}',' | '.join(o),f'| collapses {c:.2f} ({w} games) own {b:.2f}'+z)
