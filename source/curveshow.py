"""curveshow.py FILE BASE [k] : whole growth curves; score = mean of ln(GDP) over all half years, so early growth counts too"""
import sys,json,math
R=[json.loads(l) for f in sys.argv[1].split(',') for l in open(f)];E=[r for r in R if 'err' in r]
for r in E[:5]:print('ERROR',r)
B={(r['tag'],r['b']):r for r in R if 'g' in r};N=list(dict.fromkeys(r['b'] for r in R));base=sys.argv[2];K=int(sys.argv[3]) if len(sys.argv)>3 else 6
T=sorted({t for t,_ in B if all((t,n) in B for n in N)});area=lambda r:sum(map(math.log,r['g']))/len(r['g']);n0=len(B[T[0],base]['g'])
print(len(T),'countries,',n0/2,'years')
for n in N:
    s=' '.join(f"y{y}:x{math.exp(sum(math.log(B[t,n]['g'][2*y-1]) for t in T)/len(T)):.3f}" for y in range(5,n0//2+1,5));d={t:area(B[t,n])-area(B[t,base]) for t in T};o=sorted(T,key=d.get)
    print(f"{n:>6} {s} | whole curve {100*(math.exp(sum(d.values())/len(T))-1):+.2f}% better>1% {sum(v>.01 for v in d.values())} worse>1% {sum(v<-.01 for v in d.values())} | wars {sum(B[t,n]['wars'] for t in T)} revolts {sum(B[t,n]['rev'] for t in T)} dark weeks {sum(B[t,n]['dark'] for t in T)} dry {sum(B[t,n]['dry'] for t in T)}")
    if n!=base:print('       lowest',', '.join(f"{t} {100*(math.exp(d[t])-1):+.0f}%" for t in o[:K]),'| highest',', '.join(f"{t} {100*(math.exp(d[t])-1):+.0f}%" for t in o[-K:]))
