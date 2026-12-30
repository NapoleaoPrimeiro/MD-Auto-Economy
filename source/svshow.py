"""svshow.py NAME [N]: result of a whole-world survey: averages and the worst countries"""
import sys,json,glob,math
R=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'.[0-3]')) for l in open(f)];N=int(sys.argv[2]) if len(sys.argv)>2 else 25
E=[r for r in R if 'err' in r];D=sum(1 for r in R if r.get('done'));R=[r for r in R if 'g' in r and r['g0']>0]
L=[math.log(max(r['g'],.001)/r['g0']) for r in R]
w=sum(r['g0'] for r in R);print(f"{len(R)} countries, slices done {D}/4, errors {len(E)} | mean x{math.exp(sum(L)/len(L)):.3f} world total x{sum(r['g'] for r in R)/w:.3f} | wars {sum(r['war'] for r in R)} in {sum(1 for r in R if r['war'])} countries, revolts {sum(r['rev'] for r in R)} in {sum(1 for r in R if r['rev'])} | shrinking {sum(1 for x in L if x<0)} | debt>150%: {sum(1 for r in R if r['debt']>150)} | stab<30% {sum(1 for r in R if r['stab']<.3)} | warn {sum(1 for r in R if r['warn']!='[]')}")
for r in E[:5]:print(r)
for l,r in sorted(zip(L,R),key=lambda x:x[0]-0.3*x[1]['war']-0.15*x[1]['rev'])[:N]:print(f"{r['tag']} {r['g0']:.1f}->{r['g']:.1f} x{math.exp(l):.2f} stab {r['stab']} low {r['low']} rev {r['rev']} war {r['war']} debt {r['debt']} bal {r['bal']} infl {r['infl']} pp {r['pp']} dry {r['dry']} imf {r['imf']} {r['warn'] if r['warn']!='[]' else ''}")
