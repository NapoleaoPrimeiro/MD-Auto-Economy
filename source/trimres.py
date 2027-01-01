"""trimres.py GAMES.. : the trimmed lists against the untrimmed ones, per tree and in all"""
import sys,json,math,collections
G=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l)
        if 'err' in r:print(r['t'],r['k'],r['err'][-200:]);continue
        G[(r['tree'],r['t'],r['b'],r['s'])][r['k']]=r['Y']
D=collections.defaultdict(lambda:collections.defaultdict(list));H=json.load(open('data/trim_have.json'))
def sc(y,b):n=len(b);return sum(100*math.log(y[i]/b[i]) for i in range(3,n))/(n-3)
for (t,c,b,s),g in G.items():
    if 'base' not in g:continue
    for k in('a','b'):
        src=k if k in H[t] else 'a' if k=='b' and 'a' in H[t] else 'base'
        if src in g:D[t][k].append(sc(g[src],g['base']))
def ms(a):m=sum(a)/len(a);return m,(sum((x-m)**2 for x in a)/max(len(a)-1,1)/len(a))**.5
for k in('a','b'):
    v=[ms(d[k])[0] for d in D.values() if d[k]];m,e=ms(v);print(f'{k}: mean over {len(v)} trees {m:+.1f} ±{e:.1f}')
for t,d in sorted(D.items(),key=lambda x:-max(abs(ms(x[1][k])[0]) for k in('a','b') if x[1][k])):
    print(f'{t[:26]:26s}','  '.join(f"{k} {ms(d[k])[0]:+5.1f} ±{ms(d[k])[1]:4.1f} ({len(d[k])}) "+' '.join(f'{x:+.0f}' for x in d[k][:7]) for k in('a','b') if d[k]))
