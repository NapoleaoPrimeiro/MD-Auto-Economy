"""promo3.py GAMES LISTS.jsonl OUT.json : which chain goes to the front for good. Only the games of the second round count (the first one chose the candidates)"""
import sys,json,math,collections,focsafe
N=focsafe.NAMES;IN,LF,OUT=sys.argv[1:4];L={(r['tree'],r['k']):r for r in map(json.loads,open(LF))};G=collections.defaultdict(dict);o={}
for r in map(json.loads,open(IN)):
    if 'err' in r:print(r['t'],r['k'],r['err'][-150:]);continue
    G[(r['tree'],r['t'],r['b'],r['s'])][r['k']]=r['Y']
D=collections.defaultdict(lambda:collections.defaultdict(list))
for (t,*_),d in G.items():
    for k,Y in d.items():
        if k!='base' and 'base' in d:
            m=min(len(Y),len(d['base']));z=[100*math.log(Y[y]/d['base'][y]) for y in range(3,m)];D[t][k].append((sum(z)/len(z),)+tuple(100*math.log(Y[y]/d['base'][y]) for y in(5,10,15) if y<m))
for t,d in sorted(D.items()):
    R=[]
    for k,v in d.items():
        a=[x[0] for x in v];n=len(a);m=sum(a)/n;se=(sum((x-m)**2 for x in a)/max(n-1,1)/n)**.5;R.append((m,se,n,k,'/'.join(f'{sum(x[j] for x in v)/n:+.0f}' for j in range(1,len(v[0])))))
    R.sort(reverse=True)
    def good(r):
        m,se,n,k,y=r;late=sum(sum(x[-2:])/2 for x in d[k])/n;return n>=2 and m>3 and m>1.3*se and sum(x[0]>0 for x in d[k])>=.66*n and late>-2   # and not at the cost of the later years
    w=next((r for r in R if good(r)),None);m,se,n,k,y=w or R[0];ok=w is not None
    if ok:o[t]=L[(t,k)]['c']
    print(f"{t[:24]:24s} {'TAKE '+k if ok else '-'}",' | '.join(f'{k} {m:+.1f}±{se:.1f} ({y}, {n})' for m,se,n,k,y in R[:4]),'::',' > '.join(N.get(q,q) for q in L[(t,k)]['c'])[:140] if ok else '')
json.dump(o,open(OUT,'w'));print(len(o),'trees change')
