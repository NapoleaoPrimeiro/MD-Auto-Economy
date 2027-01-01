"""focwhy.py TAG YEARS [BUILD] [LIST.json] [root=md] : a game in which the player follows the list of the country's focus tree; at the end, for every focus of the list: done, or what stops it"""
import sys,json;sys.path.insert(0,'.')
import world,focusx,focpol,focsafe
from focusx import FX
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={}
A=[a for a in sys.argv[1:] if '=' not in a];tag,y=A[0],float(A[1]);b=A[2] if len(A)>2 else 'W49';L=json.load(open(A[3] if len(A)>3 else 'data/foclist_new.json'));root=next((a[5:] for a in sys.argv if a.startswith('root=')),'md203')
focpol.uselist(L);H={};old=FX.choose2
def ch(F,gd=False):
    H['F']=F;return old(F,gd)
FX.choose2=ch;r=focusx.play(tag,y,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=3,events=False,root=root)
F=H['F'];l=L.get(F.tree['id'],[]);N=focsafe.NAMES;print(tag,F.tree['id'],'list',len(l),'done in all',len(F.done));o={}
for i in l:
    if i not in F.X:s='not in the tree'
    elif i in F.done:s='done'
    elif not F.pre(i):s='needs '+' / '.join(' or '.join(('' if q in l else '(not listed) ')+N.get(q,q) for q in g if q) for g in F.X[i]['pre'] if any(g) and not any(q in F.done for q in g))
    elif not F.free(i):s='closed by another'
    elif not F.avail(i):s='condition '+json.dumps(F.X[i]['av'])[:160]
    else:s='could start'
    o.setdefault(s,[]).append(N.get(i,i))
for s,z in sorted(o.items(),key=lambda q:-len(q[1])):print(f'{len(z):3d}  {s}: ',' | '.join(z)[:200])
