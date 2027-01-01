"""panwhy.py TAG YEARS BUILD [root=md] [seed=3] [events] : a game in which the player does what the panel says; at the end what stops every other focus of the list, grouped by the focus (or condition) that is missing"""
import sys,json,collections;sys.path.insert(0,'.')
import world,focusx,focpol,focsafe
from focusx import FX
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={}
A=[a for a in sys.argv[1:] if '=' not in a and a!='events'];tag,y,b=A[0],float(A[1]),A[2];O=dict(a.split('=',1) for a in sys.argv if '=' in a);root=O.get('root','md203')
H={};focpol.usepanel();old=FX.choose2
def ch(F,gd=False):
    H['F']=F;r=old(F,gd)
    if r is None and 'none' not in H:H['none']=round(getattr(F,'t',0) or 0,2)
    return r
FX.choose2=ch;r=focusx.play(tag,y,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(O.get('seed',3)),events='events' in sys.argv,root=root)
F=H['F'];J='foclist21.json' if root=='md' and F.tree['id'] in json.load(open('data/foclist21.json')) else 'foclist.json';l=json.load(open('data/'+J)).get(F.tree['id'],[]);N=focsafe.NAMES;nm=lambda q:N.get(q) or q
# the chain of missing focuses that are not in the list, up to the first ones that could start now
def need(i,seen=()):
    """smallest number of focuses outside the list that must be done before i; None when impossible"""
    if i in F.done:return frozenset()
    if i in seen or i not in F.X or not F.free(i):return None
    o=frozenset() if i in l else frozenset((i,))
    for g in F.X[i]['pre']:
        if not any(g):continue
        c=[z for z in(need(q,seen+(i,)) for q in g if q) if z is not None]
        if not c:return None
        o|=min(c,key=lambda s:(len(s),sorted(s)))
    return o
G=collections.defaultdict(list);done=[i for i in l if i in F.done]
for i in l:
    if i in F.done or i not in F.X:continue
    s=need(i)
    G['cannot any more' if s is None else ' + '.join(sorted(nm(q) for q in s)) if s else 'condition '+json.dumps(F.X[i]['av'])[:150] if F.pre(i) else 'waits for a listed focus'].append(nm(i))
print(tag,F.tree['id'],'list',len(l),'done',len(done),'no advice from',H.get('none'))
for k,z in sorted(G.items(),key=lambda q:-len(q[1])):print(f'{len(z):4d}  {k[:170]} -> ',' | '.join(z)[:130])
