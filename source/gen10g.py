"""Part G: which technologies to research next, and which special project to start. Advice only: the game gives mods no way to start research.
Every technology gets its worth for each unit of research; a technology that opens better ones is counted together with them
(Horn's rule), so a cheap key to good technologies comes early. The worth of every kind of effect was measured in the simulator (resw.py)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from dsl import *
import world,resw,collections,re,vers
D=world.data(HERE+'md203')
EC=('industry.txt','engineering.txt')
NEVER={'lte'}   # only one of LTE and WiMAX can be researched, and WiMAX gives more
YMAX=2060
# effects whose worth changes from country to country -> temporary variable that holds it
STATE={'a':'t.ra','l':'t.rl','f':'t.rf','k':'t.rk','u':'t.ru','x':'t.rx'}
KEY={e:k for k,(E,n,f) in resw.EF.items() for e in E}
UN={t:n for k,(L,n) in resw.UL.items() for t in L}
def has(n):return f'{{MDAE_tech_{n} = yes}}' if n in vers.TECH else f'tech({n})'   # 34 technologies have another name in 2.1
def lab(n):return f'MDAE_lab_{n} = yes' if n in vers.TECH else f'is_researching_technology = {n}'
def children():return {n:[q for q in x['paths'] if q in D.techs and D.techs[q]['file'] in EC] for n,x in D.techs.items() if x['file'] in EC}
def gate(x):
    """condition of the technology itself: only special projects block a few of them"""
    s=[]
    for z,_ in x['allow']:
        t=str(z)
        if 'La Resistance' in t:return None
        s+=[f'{{is_special_project_completed = sp:{q}}}' for q in re.findall(r"sp:(\w+)",t)]
    return s
def build_list():
    C=children();U={}
    for n in C:
        x=D.techs[n];g=gate(x)
        if g is None or x['year']>YMAX or n in NEVER:continue
        T=collections.Counter()
        for a,z in x['mod'].items():
            k=KEY.get(a)
            if not k:continue
            if k in STATE:T[STATE[k]]+=z
            else:T['']+=z*resw.EF[k][1]
        if n in UN:T['']+=UN[n]
        U[n]=(x,{k:v for k,v in T.items() if abs(v)>1e-9},g)
    # keep a technology when it is worth something itself or leads to one that is
    keep=set()
    def good(n,seen=()):
        if n not in U or n in seen:return False
        r=[good(q,seen+(n,)) for q in C[n]];T=U[n][1];ok=T.get('',0)>0 or any(k for k in T) or any(r)
        if ok:keep.add(n)
        return ok
    for n in C:good(n)
    P={n:[q for q in C if n in C[q]] for n in keep}
    order=[];seen=set()
    def visit(n):
        if n in seen:return
        seen.add(n)
        for q in C[n]:
            if q in keep:visit(q)
        order.append(n)
    for n in sorted(keep,key=lambda n:(D.techs[n]['year'],n)):visit(n)
    return [(i+1,n,*U[n],[q for q in C[n] if q in keep],P[n]) for i,n in enumerate(order)]
def research():
    E=resw.EF;L=build_list();I={n:i for i,n,*_ in L};s=f'''
# Which technologies help the economy most, for the panel. Worth in % of GDP per year for each unit of research
MDAE_research:
    MDAE_read!
    t.r1 := 0
    t.r2 := 0
    t.r3 := 0
    t.r4 := 0
    v.tech1 := 0
    v.tech2 := 0
    v.tech3 := 0
    v.tech4 := 0
    # better farming counts as much as your farm districts weigh in the economy
    t.ra := min(agriculture_district_total*25*t.pr/t.gdp*100, 60)*{E['a'][1]:.4g}
    # building slots only when they run out
    t.rl := {E['l'][1]:.4g}
    if v.free < 12:
        t.rl := 3
    t.rf := {E['f'][1]:.4g}
    t.rk := {E['k'][1]:.4g}
    t.ru := {E['u'][1]:.4g}
    t.rx := {E['x'][1]:.4g}
    if flag(MDAE_dry):
        t.rf *= 4
        t.rk *= 2
        t.ru *= 4
        t.rx *= 4
'''
    for i,n,x,T,g,ch,pa in L:
        y=x['year'];c=['!'+has(n)]+([f'{{date > {y-1}.7.1}}'] if y>2000 else [])+g
        w=[f'{k}*{v:.4g}' for k,v in T.items() if k]+([f'{T[""]:.4g}'] if '' in T else [])
        s+=f'''    # {n} ({y})
    t.u{i} := 0
    t.c{i} := 1
    if {' & '.join(c)}:
        t.u{i} := {' + '.join(w) or '0'}
        t.c{i} := {x['cost']:.4g}
'''
        # before its year a technology takes longer
        if y>2000:s+=f'''        if {{date < {y}.1.1}}:
            t.c{i} *= 1.3
'''
        for q in ch:
            j=I[q];o=[p for p in pa_all(q) if p!=n];k=f' & {" & ".join("!"+has(p) for p in o)}' if o else ''
            s+=f'''        t.x := t.u{j}*t.c{i}
        t.y := t.u{i}*t.c{j}
        if t.x > t.y{k}:
            t.u{i} += t.u{j}
            t.c{i} += t.c{j}
'''
        p=[has(q) for q in pa_all(n)]
        al=[f'{{NOT = {{ {lab(n)} }}}}']+([p[0]] if len(p)==1 else ['any('+' | '.join(p)+')'] if p else [])
        s+=f'''        if {' & '.join(al)}:
            t.n := {i}
            t.r := t.u{i}/t.c{i}
            MDAE_rank_tech!
'''
    s+='''
# Keeps the four best technologies in order
MDAE_rank_tech:
    if t.r > t.r4 & t.r > 0.001:
        t.r4 := t.r
        v.tech4 := t.n
        if t.r > t.r3:
            t.r4 := t.r3
            v.tech4 := v.tech3
            t.r3 := t.r
            v.tech3 := t.n
            if t.r > t.r2:
                t.r3 := t.r2
                v.tech3 := v.tech2
                t.r2 := t.r
                v.tech2 := t.n
                if t.r > t.r1:
                    t.r2 := t.r1
                    v.tech2 := v.tech1
                    t.r1 := t.r
                    v.tech1 := t.n
'''
    return s
def pa_all(n):
    """all parents of a technology, also the ones the list leaves out"""
    return [q for q,x in D.techs.items() if n in x['paths'] and x['file'] in EC]
def renamed():return sorted({q for _,n,*_ in build_list() for q in [n,*pa_all(n)] if q in vers.TECH})
def names():return [(i,n) for i,n,*_ in build_list()]
if __name__=='__main__':
    L=build_list();print(len(L),'technologies');t=build(research());print(len(t.split('\n')),'lines');print(t[:5000])
