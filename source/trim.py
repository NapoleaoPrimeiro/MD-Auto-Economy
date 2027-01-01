"""trim.py [-q] : the last cleaning of the lists of national focuses (used by mkfoc.py).
A focus stays when the trial saw a worth in it, when its name speaks of the economy, when it was read by hand and found useful (keepnames.py), or when it opens one of these.
Names about the army, parties or foreign policy need a real worth. Focuses behind a door that the list itself does not open stay: they are for a player who goes that way"""
import sys,json,collections,re;sys.path.insert(0,'.')
import focsafe,focusdata
from keepnames import KEEP
N=focsafe.NAMES
MIL=re.compile(r"army|armies|armed|military|militari|defen[cs]e|defensive|forces|naval|navy|(?<!sub)marine(?!r)|air ?force|aerial|aviation|weapon|arms(?! of)|tanks?(?![a-z])|brigade|battalion|troops|soldier|infantry|artillery|missile|rocket|fighter|bomber|helicopter|submarine|frigate|corvette|destroyer|carrier(?! restr)|drone|uav|officer|doctrine|police|intelligence|security(?! improv| expan)|guard(?![a-z])|war(?![a-z])|combat|strike(?!s)|sky|skies|peacekeep|militia|special unit|commando|patrol|airborne|howitzer|rifle|drills?(?![a-z])|general staff|command(?!er)|conscript|draft|mobili[sz]ation|warhead|deterr",re.I)
# no worth in the trial, but whole games without them end with a smaller economy (they make the army cheaper, bring a factory or open a better order)
STAY=set("""SER_avia SER_new_air_lines SER_pereosnash SER_genshtab SER_training SER_uchenia SER_slujba EGY_prop_us_sec_exp CUB_defense_strategy CUB_mass_army ABK_artshakh_friend ABK_transnistria_friend""".split())
# here the harder cut did better: also out with economic names that stand behind a useless door
HARD=('china_focus',)
def worth(files):
    W=collections.defaultdict(dict)
    for f in files:
        for t,R in json.load(open(f)).items():
            for r in R if isinstance(R,list) else [R]:
                for i,v in (r.get('V') or {}).items():
                    if v is not None:W[t][i]=max(v,W[t].get(i,-9))
    return W
def grade(i,w):
    """2 = worth it by itself, and worth the doors before it; 1 = stays when nothing useless stands before it; 0 = goes, unless it opens a 2"""
    n=N.get(i,i).strip();v=w.get(i) if w else None;e=focsafe.econ(i)
    if n in KEEP:return 2 if v is None or v>0 else 1
    if MIL.search(n):return 2 if v is not None and v>=(.05 if e else .25) else 0
    if focsafe.party(i) or focsafe.views(i):return 2 if v is not None and v>=.25 else 0
    if v is None:return 2 if e else 1
    return 2 if v>0 else 1 if e else 0
def trim(t,l,X,W,keep=(),strict=None):
    """(what stays, what goes)"""
    if strict is None:strict=t in HARD
    S=[i for i in l if i in X];w=W.get(t);Q={i:2 if i in keep or i in STAY else grade(i,w) if strict else 2*(focsafe.econ(i) or grade(i,w)>0) for i in S};k={i for i in S if Q[i]==2};ch=True
    while ch:
        ch=False
        for i in S:
            if i in k:
                for g in X[i]['pre']:
                    g=[q for q in g if q in Q]
                    if g and not any(q in k for q in g):k.add(max(g,key=lambda q:(Q[q],-S.index(q))));ch=True
    ch=True
    while ch:
        n=[i for i in S if i not in k and Q[i]==1 and all(any(q in k for q in g) for g in ([q for q in g if q in Q] for g in X[i]['pre']) if g)];k|=set(n);ch=bool(n)
    return [i for i in l if i in k or i not in X],[i for i in l if i not in k and i in X]
if __name__=='__main__':
    _,X=focusdata.load(focsafe.SP+'md203');L=json.load(open('data/foclist.json'));W=worth(['data/fill1_V.json','data/fill0_V.json']);a=b=0
    for t,l in sorted(L.items()):
        k,d=trim(t,l,X,W);a+=len(l);b+=len(d);w=W.get(t,{})
        if '-q' not in sys.argv:print(f'{t} {len(l)}->{len(k)}:','|'.join(N.get(i,i).strip()+(f' {w[i]:.1f}' if i in w else '') for i in d))
    print('all',a,'out',b)
