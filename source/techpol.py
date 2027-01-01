"""techpol.py : research order by value per cost with Horn's rule: a technology that opens better ones counts together with them.
use(W0weights) replaces World.order. A weight is the worth of 1.0 of an effect in % of GDP per year; it may be a function of the country"""
import world
EC=('industry.txt','engineering.txt')
def tree(D):
    C={}
    for n,x in D.techs.items():
        if x['file'] in EC:C[n]=[q for q in x['paths'] if q in D.techs and D.techs[q]['file'] in EC]
    return C
def index(W,w,uw,ahead=.5):
    """dictionary technology -> index, for the technologies that are not known yet and whose year has come (or comes within 'ahead' years)"""
    D=W.D;T=W.main.ex['techs'];y=W.year+W.day/365;C=W.D.__dict__.setdefault('_tree',None) or tree(D);D._tree=C;B={};L=[(k,a) for k,a in w.items() if a]
    ww={k:(a(W) if callable(a) else a) for k,a in w.items()}
    def blk(n,dep=0):
        if n in B:return B[n]
        x=D.techs[n]
        if n in T or x['year']>y+ahead or dep>40:B[n]=(0.0,0.0,()) ;return B[n]
        u=sum(ww[a]*z for a,z in x['mod'].items() if a in ww)
        z=uw.get(n);u+=(z(W) if callable(z) else z) if z else 0.0
        c=x['cost']*(1+max(0.0,x['year']-y))
        if x['allow'] and not W.techok(n):u=0.0;c=99.0   # cannot be started now
        K=sorted((blk(q,dep+1) for q in C[n] if q not in T),key=lambda b:-(b[0]/b[1] if b[1] else -9))
        for U,Z,_ in K:
            if Z and U/Z>u/c:u+=U;c+=Z
        B[n]=(u,c,());return B[n]
    return {n:(lambda b:b[0]/b[1] if b[1] else -9.0)(blk(n)) for n in C if n not in T}
def use(w,uw={},ahead=.5):
    def order(W):
        I=index(W,w,uw,ahead);y=W.year+W.day/365
        # lab() divides by the same penalty for being early: undo it here, it is already in the cost
        return lambda n:I.get(n,-9.0)*(1+max(0.0,W.D.techs[n]['year']-y))
    world.World.order=order
