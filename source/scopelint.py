"""scopelint.py MODFOLDER|EFFECTSFILE : which MDAE_ variables are written and read in which kind of scope; reports reads where nothing of that kind ever writes. Flags are checked the same way (set and asked for), names of scripted triggers and effects must exist"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,collections,glob,os
sys.path.insert(0,HERE)
from pdx import parse
f=sys.argv[1]
FS=glob.glob(f.rstrip('/')+'/common/scripted_effects/*.txt') if os.path.isdir(f) else [f]
D=os.path.dirname(os.path.dirname(FS[0]))+'/'
t=[x for q in FS for x in parse(open(q,encoding='utf-8-sig').read())]
TR={k for q in glob.glob(D+'scripted_triggers/*.txt') for k,_,v in parse(open(q,encoding='utf-8-sig').read()) if isinstance(v,list)}   # scripted triggers
FSET=collections.defaultdict(set);FASK=collections.defaultdict(lambda:collections.defaultdict(set))
W=collections.defaultdict(set);R=collections.defaultdict(lambda:collections.defaultdict(set))
SETV={'set_variable','add_to_variable','subtract_from_variable','multiply_variable','divide_variable','clamp_variable','round_variable','set_variable_to_random'}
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
        if k in('set_country_flag','set_global_flag','clr_country_flag','clr_global_flag','has_country_flag','has_global_flag','modify_country_flag','modify_global_flag','set_state_flag','has_state_flag','clr_state_flag'):
            n=v if isinstance(v,str) else next((z for q,_,z in v if q=='flag'),None);w=('global' if 'global' in k else 'state' if 'state' in k else 'state?' if s=='state' and 'country' in k else s)
            if n and 'MDAE' in n:(FSET[n.split('@')[0]].add(w) if k.startswith(('set_','modify_')) else FASK[n.split('@')[0]][w].add(eff))
            if isinstance(v,list):rd([z for z in v if z[0]!='flag'],s,eff)
            continue
        if k=='set_temp_variable':
            for q in v:
                if len(q)==3 and str(q[0]).startswith('MDAE_'):W[q[0]]|={'country','state','other'}
        if k=='set_variable_to_random' and isinstance(v,list):
            for q in v:
                if q[0]=='var':W[q[2]].add(s)
            continue
        if k=='round_variable' and isinstance(v,str):
            rd(v,s,eff)
            W[v].add(s)
            continue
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
        if k=='add_to_array' and isinstance(v,list):
            for q in v:
                if len(q)==3 and str(q[0]).startswith('MDAE_'):W[q[0]].add(s);rd(q[2],s,eff)
            continue
        if isinstance(v,list):
            n=kind(k,s,None)
            if k and k.startswith('MDAE_') and k not in TR:R[k][s].add(eff)
            walk(v,n,eff)
        elif k in TR and v in('yes','no'):pass
        elif k and k.startswith('MDAE_') and v in('yes','no'):print('NO SUCH EFFECT OR TRIGGER',k,eff);miss.add(k)
        else:rd(v,s,eff);rd(k,s,eff)
miss=set()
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
bad=len(miss)
# saves of older versions of the mod can still hold these; only the part that converts them asks
OLD={'MDAE_upgrade','MDAE_satellites_end'};OLDNAME={'MDAE_no_sats','MDAE_space'};old=set()
other=''.join(open(q,encoding='utf-8-sig').read() for q in glob.glob(D+'**/*.txt',recursive=True) if q not in FS)
for n in sorted(FASK):
    for s_,e in FASK[n].items():
        # a flag may also be set by a decision, an event of the mod or an on_action
        if n in OLDNAME or e<=OLD:old.add(n);continue
        if s_ not in FSET.get(n,set()) and s_!='other' and not re.search(r'set_(country|global)_flag = (\{ flag = )?'+re.escape(n)+r'\b',other):print('FLAG asked for in',s_,'but never set there:',n,sorted(e)[:4]);bad+=1
for n in sorted(R):
    if n in E:continue
    for s,e in R[n].items():
        if e<=OLD:old.add(n) if s not in W.get(n,set()) else None;continue
        if s not in W.get(n,set()) and s!='other' :
            if n.startswith(('MDAE_no_','MDAE_x_','MDAE_up_','MDAE_dn_','MDAE_off_','MDAE_set_','MDAE_enabled')):continue
            print('READ in',s,'but never written there:',n,sorted(e)[:4]);bad+=1
for k,s in calls.items():
    if s!={'country'}:print('effect',k,'called in',s)
print('only in saves of older versions:',sorted(old))
print('variables',len(R),'flags',len(FASK),'scripted triggers',len(TR),'problems',bad)
sys.exit(bool(bad))
