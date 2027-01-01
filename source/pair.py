"""pair.py FILE REF NEW [years=5,10] : difference in log-% per country over the seeds, with its error"""
import sys,json,math,collections,statistics as S
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=') for a in sys.argv[1:] if '=' in a);f,ref,new=A[:3];Y=[int(x) for x in O.get('years','5,10').split(',')];D=collections.defaultdict(dict)
for l in open(f):
    r=json.loads(l)
    if 'err' in r:print('ERR',r['t'],r['m'],r['err'][-120:]);continue
    D[r['t']][r['m'],r['s']]=r
g=lambda r,y:100*math.log(r['Y'][y][0]/r['Y'][0][0])
for t,d in D.items():
    s=sorted(k[1] for k in d if k[0]==ref and (new,k[1]) in d)
    if not s:continue
    o=[]
    for y in Y:
        x=[g(d[new,k],y)-g(d[ref,k],y) for k in s if len(d[new,k]['Y'])>y and len(d[ref,k]['Y'])>y];o.append('y%d %+6.1f ± %4.1f (%d up)'%(y,S.mean(x),S.stdev(x)/len(x)**.5 if len(x)>1 else 0,sum(z>0 for z in x)))
    c=lambda m:sum(d[m,k]['bk'].get('collapse',0) for k in s);v=lambda m:sum((d[m,k].get('pr') or {}).get('revolts',0) for k in s)
    print(t,len(s),'games',' | '.join(o),'| x%.1f -> x%.1f'%tuple(math.exp(S.mean(g(d[m,k],Y[-1]) for k in s)/100) for m in(ref,new)),'| collapses',c(ref),c(new),'revolts',v(ref),v(new))
