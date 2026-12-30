import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import json,glob,math,sys
SP=HERE
def load(n):
    R={}
    for f in sorted(glob.glob(SP+n+'.?')):
        for l in open(f):
            try:r=json.loads(l)
            except Exception:continue
            if 'g' in r:R[r['tag']]=r
    return R
N=sys.argv[1:3];show=int(sys.argv[3]) if len(sys.argv)>3 else 8
A,B=load(N[0]),load(N[1]);T=sorted(set(A)&set(B))
gm=lambda R:math.exp(sum(math.log(R[t]['g']/R[t]['g0']) for t in T)/len(T))
tot=lambda R:sum(R[t]['g'] for t in T)/sum(R[t]['g0'] for t in T)
su=lambda R,k:sum(R[t][k] for t in T)
print(len(T),'countries in both')
for n,R in zip(N,(A,B)):
    print(f"{n}: mean x{gm(R):.3f} world x{tot(R):.3f} civil wars {su(R,'war')} in {sum(1 for t in T if R[t]['war'])} revolts {su(R,'rev')} in {sum(1 for t in T if R[t]['rev'])} debt>150% {sum(1 for t in T if R[t]['debt']>150)} stab<30% {sum(1 for t in T if R[t]['stab']<.3)} shrinking {sum(1 for t in T if R[t]['g']<R[t]['g0'])}")
q=lambda R,t:R[t]['g']/R[t]['g0']
D=sorted(T,key=lambda t:math.log(q(B,t))-math.log(q(A,t)))
f=lambda t:f"{t} x{q(A,t):.2f}->x{q(B,t):.2f} (wars {A[t]['war']}->{B[t]['war']}, revolts {A[t]['rev']}->{B[t]['rev']}, stab {A[t]['stab']}->{B[t]['stab']}, debt {A[t]['debt']}->{B[t]['debt']})"
if show:print('lowest:',*map(f,D[:show]),sep='\n ');print('highest:',*map(f,D[-show:]),sep='\n ')
