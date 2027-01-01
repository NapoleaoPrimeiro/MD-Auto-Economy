"""rdgp.py FILE.. [y=10,15] [only=TAGS] [top=N] [drop=PREFIX,..] [min=GAMES] : effects of all settings by a Gaussian process: main slopes + curves + slopes that differ between countries + interactions of two settings + noise.
Every country has its own amount of chance, and single odd games count less. The sizes of all parts are found from the data (expectation maximisation)"""
import os;os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,json,math,numpy as np
from scipy.linalg import cho_factor,cho_solve
def load(fs):return [r for f in fs for r in map(json.loads,open(f)) if 'err' not in r]
class GP:
    def __init__(s,R,ys,drop=(),it=25,nu=5.0,yf=None,gam=1.0):
        s.N=[k for k in sorted({k for r in R for k in r['x']}) if k not in('f_v3','f_on') and not any(k.startswith(d) for d in drop)];s.T=sorted({r['t'] for r in R});s.R=R
        s.y=np.array([yf(r) if yf else sum(math.log(r['Y'][q-1][0]/r['g0']) for q in ys)/len(ys)*100 for r in R]);s.X=np.array([[r['x'].get(k,0.0) for k in s.N] for r in R]);s.c=np.array([s.T.index(r['t']) for r in R]);X=s.X;n=s.n=len(R);ver=np.array([3 if r['i']>=100000 else 2 if r['x'].get('f_v3') else 1 if r['x'].get('f_on') else 0 for r in R])
        # every country, every version of the focus player and every pair of both has a level of its own
        D=(s.c[:,None]==s.c[None])*1.0;VV=(ver[:,None]==ver[None])*1.0;s.lev=1e4*D+400*VV+200*D*VV;L=X@X.T;Q=(X**2)@(X**2).T;s.K=[L,Q,D*L,(L*L-Q)/2];s.t=np.array([1.0,.5,.2,.02])**1;nc=len(s.T);s.s2=np.full(nc,float(np.var(s.y-np.array([s.y[s.c==i].mean() for i in range(nc)])[s.c]))*.6);w=np.ones(n)
        dk=[np.diag(k).mean() for k in s.K]
        for z in range(it):
            nv=s.s2[s.c]/w;s.m=(s.s2/np.exp(np.log(s.s2).mean()))**(gam/2);s.m/=s.m.mean();mm=s.m[s.c][:,None]*s.m[s.c][None];M=s.lev+mm*sum(a*k for a,k in zip(s.t,s.K))
            M[np.diag_indices(n)]+=nv;C=cho_factor(M,lower=True,check_finite=False);a=cho_solve(C,s.y,check_finite=False);Ki=cho_solve(C,np.eye(n),check_finite=False)
            s.C,s.a=C,a;s.lml=float(-.5*s.y@a-np.log(np.diag(C[0])).sum()-.5*np.log(w).sum()*0)
            if z==it-1:break
            # sizes of the parts: fixed point of the marginal likelihood
            for j,k in enumerate(s.K):
                num=a@((mm*k)@a);den=float((Ki*k*mm).sum());s.t[j]=max(1e-6,s.t[j]*(max(num,1e-9)/max(den,1e-9))**.7)
            e=nv*a;v=np.maximum(nv-nv*nv*np.diag(Ki),0)
            for i in range(nc):
                q=s.c==i;s.s2[i]=max(.05,((w[q]*(e[q]**2+v[q])).sum()+2*4.0)/(q.sum()+2))
            w=(nu+1)/(nu+(e**2+v)/s.s2[s.c])
        s.w=w;s.Ki=Ki
    def slopes(s):
        o={};Z=s.X*s.m[s.c][:,None];X2=s.X**2*s.m[s.c][:,None];A=s.Ki@Z;B=s.Ki@X2
        for j,k in enumerate(s.N):
            l=s.t[0]*(Z[:,j]@s.a);vl=s.t[0]-s.t[0]**2*(Z[:,j]@A[:,j]);q=s.t[1]*(X2[:,j]@s.a);vq=s.t[1]-s.t[1]**2*(X2[:,j]@B[:,j]);o[k]=(l,math.sqrt(max(vl,1e-9)),q,math.sqrt(max(vq,1e-9)))
        return o
    def country(s,k):
        j=s.N.index(k);l=s.slopes()[k][0];return {t:s.m[i]*(l+s.t[2]*s.m[i]*float((s.X[:,j]*(s.c==i))@s.a)) for i,t in enumerate(s.T)}
    def pairs(s,top=12):
        A=(s.X*(s.a*s.m[s.c])[:,None]).T@s.X*s.t[3];o=[(float(A[i,j]),s.N[i],s.N[j]) for i in range(len(s.N)) for j in range(i)];o.sort(key=lambda z:-abs(z[0]));return o[:top]
def best(l,q):
    c=[(0.0,0.0),(1.0,l+q),(-1.0,q-l)]
    if q<0:x=max(-1,min(1,-l/(2*q)));c.append((x,l*x+q*x*x))
    return max(c,key=lambda z:z[1])
if __name__=='__main__':
    fs=[a for a in sys.argv[1:] if '=' not in a];o=dict(a.split('=') for a in sys.argv[1:] if '=' in a);ys=[int(z) for z in o.get('y','10,15').split(',')];R=[r for r in load(fs) if len(r['Y'])>=max(ys) and ('only' not in o or r['t'] in o['only'].split(','))]
    g=GP(R,ys,tuple(x for x in o.get('drop','').split(',') if x),gam=float(o.get('gam',1.0)));print(g.n,'games; usual slope %.2f%%, curve %.2f%%, extra slope of a country %.2f%%, interaction %.2f%%'%tuple(np.sqrt(g.t)),'chance: middle %.1f%%, from %.1f%% to %.1f%%'%(np.sqrt(np.median(g.s2)),np.sqrt(g.s2.min()),np.sqrt(g.s2.max())))
    S=g.slopes()
    for k,(l,sl,q,sq) in sorted(S.items(),key=lambda z:-abs(z[1][0]/z[1][1]))[:int(o.get('top',60))]:
        x,b=best(l,q);print(f'{k:9s} slope {l:+5.2f} ±{sl:.2f} {"**" if abs(l)>3*sl else "*" if abs(l)>2*sl else "":2s} curve {q:+5.2f} ±{sq:.2f} {"*" if abs(q)>2*sq else " "} best at {x:+.2f}: {b:+.1f}')
    if 'pairs' in o:print('strongest pairs',[(round(a,2),i,j) for a,i,j in g.pairs(8)])
    if 'shift' in o:
        q={k:round(.6*math.tanh(l/sl/3),3) for k,(l,sl,_,_) in S.items() if not(k[:2]=='f_' and k[-1]!='3')};json.dump(q,open(o['shift'],'w'));print(len(q),'shifts written')
