"""which MDAE_ variables are written and read in which kind of scope; reports reads where nothing of that kind ever writes"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,collections
sys.path.insert(0,HERE)
from pdx import parse
f=sys.argv[1]
t=parse(open(f,encoding='utf-8-sig').read())
W=collections.defaultdict(set);R=collections.defaultdict(lambda:collections.defaultdict(set))
SETV={'set_variable','add_to_variable','subtract_from_variable','multiply_variable','divide_variable','clamp_variable','round_variable'}
def kind(k,cur,prev):
    if k in('every_owned_state','random_owned_state','every_controlled_state','any_owned_state','capital_scope') or re.match(r'var:mdt_(st_|slot|state)',k):return 'state'
    if k in('ROOT',):return 'country'
    if k in('every_other_country','every_neighbor_country','PREV') or re.match(r'var:mdt_(seller|target)',k):return 'other'
    return cur
names=re.compile(r'(?<![\w.@])((?:ROOT\.|PREV\.|THIS\.)?)(MDAE_\w+)')
calls=collections.defaultdict(set)
E={k for k,_,v in t if isinstance(v,list)}
def walk(L,s,eff):
    for x in L:
        if len(x)<3:continue
        k,o,v=x
        if k in E and v=='yes':calls[k].add(s);continue
        if k in SETV:
            for q in v:
                if len(q)!=3:print('ODD',k,v);continue
                a,_,b=q
                if a in('var','value','min','max') and k in('clamp_variable','round_variable'):
                    if a=='var':W[b].add(s)
                    continue
                if a and a.startswith('MDAE_'):W[a].add(s)
                rd(b,s,eff)
            continue
        if isinstance(v,list):
            n=kind(k,s,None)
            if k and k.startswith('MDAE_'):R[k][s].add(eff)
            walk(v,n,eff)
        else:rd(v,s,eff);rd(k,s,eff)
def rd(b,s,eff):
    if isinstance(b,list):
        for x in b:
            if len(x)>=3:rd(x[2],s,eff);(rd(x[0],s,eff) if x[0] and 'MDAE_' in x[0] else None)
        return
    if b is None:return
    for p,n in names.findall(str(b)):
        R[n]['country' if p=='ROOT.' else s].add(eff)
for k,_,v in t:
    if isinstance(v,list):walk(v,'country',k)
bad=0
for n in sorted(R):
    if n in E:continue
    for s,e in R[n].items():
        if s not in W.get(n,set()) and s!='other' :
            if n.startswith(('MDAE_no_','MDAE_x_','MDAE_up_','MDAE_dn_','MDAE_off_','MDAE_set_','MDAE_enabled')):continue
            print('READ in',s,'but never written there:',n,sorted(e)[:4]);bad+=1
for k,s in calls.items():
    if s!={'country'}:print('effect',k,'called in',s)
print('variables',len(R),'problems',bad)
