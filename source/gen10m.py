"""Part M: the special decisions of countries. Every decision of Millennium Dawn that only changes the economy gets a worth (natcomp.py) and takes part in the choice of the next move;
decisions without a price in Political Power are taken at once. The list is made from Millennium Dawn's own files, with its own conditions, prices and waiting times"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from dsl import *
import natcomp,natlist,aidec,json,re,os,collections
SP=HERE
FIRST=1000
Q={'log','custom_effect_tooltip','newline','tooltip','force_update_dynamic_modifier'}
def norm(b):
    if not isinstance(b,list):return b
    o=[]
    for k,op,v in b:
        if k=='custom_trigger_tooltip' and isinstance(v,list):o+=[x for x in norm(v) if x[0]!='tooltip'];continue
        if k in Q:continue
        o.append((k,op,norm(v)))
    return o
K=('visible','available','custom_cost_trigger','complete_effect','remove_effect','modifier','cost','days_remove','days_re_enable')
def clean(b):
    """a condition without its help texts"""
    return natcomp.raw(norm(b))
def consts(t,C):return re.sub(r'@(\w+)',lambda m:f'{C[m[1]]:g}' if m[1] in C else m[0],t)
def cond(d,cat):
    o=[]
    for b in(cat.get('visible'),cat.get('available'),d.get('visible'),d.get('available'),d.get('custom_cost_trigger')):
        if isinstance(b,list) and b:o.append(clean(b))
    t=consts(' '.join(x for x in o if x),d['_C']);t=re.sub(r'\bis_ai = no\b','',t);return re.sub(r' +',' ',t).strip()
def allow(d,cat):
    o=[clean(b) for b in(cat.get('allowed'),d.get('allowed')) if isinstance(b,list) and b];t=' '.join(x for x in o if x);return re.sub(r'\balways = yes\b','',t).strip()
CHOICE=json.load(open(SP+'natchoice.json')) if os.path.exists(SP+'natchoice.json') and not os.environ.get('NATALL') else None   # name -> reason when left out
NUM=json.load(open(SP+'natids.json')) if os.path.exists(SP+'natids.json') else {}
def ids(n):
    if n not in NUM:NUM[n]=max(NUM.values(),default=0)+1
    return NUM[n]
def entries():
    """[(number, name, [(version, decision, category, compiled lines, fits both)])]"""
    natcomp.setup();A,_=natlist.clean('md203',True);B,_=natlist.clean('md',True);CA=aidec.load(SP+'md203')[1];CB=aidec.load(SP+'md')[1];R=[];lim=os.environ.get('NATONLY')
    for n in sorted(set(A)|set(B)):
        # A newer MD checkout may add decisions we have never simulated.
        # Discovery builds can opt in with NATALL, release builds use the reviewed list.
        if CHOICE is not None:
            if n not in CHOICE or CHOICE[n]:continue
            if n not in NUM:raise ValueError(f'Assign a permanent ID in natids.json for {n}')
        no=ids(n)
        if lim and not re.search(lim,n):continue
        v=[]
        a=A.get(n);b=B.get(n)
        if a and b and all(norm(a['d'].get(k))==norm(b['d'].get(k)) for k in K):v=[('',a['d'],CA)]
        else:v=([('old',a['d'],CA)] if a else [])+([('new',b['d'],CB)] if b else [])
        R.append((FIRST+no,n,v))
    return R
def price(d):
    z=d.get('cost','0');C=d['_C']
    if isinstance(z,list):return None
    if z.startswith('@'):return C.get(z[1:])
    try:return float(z)
    except ValueError:return z
def num_(d,k):
    z=d.get(k,'0');C=d['_C'];z=C.get(z[1:],0) if isinstance(z,str) and z.startswith('@') else z
    try:return float(z)
    except (ValueError,TypeError):return None
def gives(b):
    """Political Power the start effect itself gives (to see afterwards whether the game took the price)"""
    s=0.0
    for k,_,v in b or []:
        if k=='add_political_power' and isinstance(v,str):
            try:s+=float(v)
            except ValueError:return None
        elif isinstance(v,list) and k not in('random_list',) and 'add_political_power' in natcomp.raw(v):return None
    return s
SKIPPED={}
# a dam can be built only once; Millennium Dawn forgot to say so
ONCE={f'NIG_construct_the_{x}_hydroelectric_power_plant' for x in('gurara','kashimbila','mambilla','zungeru')}
# Ending the use of child soldiers takes many steps. Every step is worth its share of the end: an army that costs a quarter less, and a steadier country
CHILD={'Large_Scale_Demobilization':['t.gv := t.ch_r*100'],'Child_Soldier_Demobilization':['t.gv := t.ch_r*50'],'Small_Scale_Demobilization':['t.gv := t.ch_r*20'],'Confirm_an_End_to_Child_Soldier_Recruitment':['t.gv := t.ch_r*50'],
 'Subsidize_Reintegration':['t.lump := 0.5','if child_soldiers_recruitment > 0 & t.ch_v > 0 & child_soldiers < 3001:','    t.gv := 100']+(['else:','    t.ds := 0.01'] if P['kid']==1 else [])}
CHILDMORE={'Child_Soldier_Demobilization':' & !{check_variable = { child_soldiers > 10000 }}','Small_Scale_Demobilization':' & !{check_variable = { child_soldiers > 2000 }}'}
def child():
    A,_=natlist.clean('md203',True);c=natcomp.Comp('md203',A['Confirm_an_End_to_Child_Soldier_Recruitment']['d']);L=[x.replace('t.lam','t.nat_lam') for x in c.lines('    ')]
    return '''
# What is it worth to end the use of child soldiers, for every Political Power that it still takes?
MDAE_nat_child:
    MDAE_zero!
    t.nat_pp := 0
'''+'\n'.join(L)+'''
    t.x := t.dm*t.k*0.5 + t.soft
    MDAE_money_worth!
    t.ch_v := t.dm*t.k*t.lam + t.gv + t.ds*100*t.sig + t.dp*t.ppd
    t.x := max(child_soldiers_recruitment, 0)
    t.ch_v -= t.x*0.5/t.gdp*15*t.lam
    t.x := min(child_soldiers, 10000)
    t.y := max(child_soldiers - 10000, 0)*0.02 + max(t.x - 2000, 0)*0.05 + min(t.x, 2000)*0.2 + 50
    t.ch_r := max(t.ch_v, 0)/t.y
'''
def make():
    G=collections.OrderedDict();act=collections.OrderedDict();names={}
    for i,n,V in entries():
        for ver,d,CAT in V:
            cat=CAT.get(d['_cat'],{});c=natcomp.Comp('md' if ver=='new' else 'md203',d);L=[x.replace('t.lam','t.nat_lam') for x in c.lines('        ')];p=price(d);days=num_(d,'days_remove');wait=num_(d,'days_re_enable')
            why='nothing of worth' if not c.n and n not in CHILD else 'unknown: '+', '.join(c.unknown) if c.unknown else 'price' if p is None else 'days' if days is None or wait is None else ''
            if 'is_ai = yes' in re.sub(r'NOT = \{ is_ai = yes \}','',allow(d,cat)+' '+cond(d,cat)):why='only for the AI'
            if why:SKIPPED[n,ver]=why;continue
            if n in CHILD:L=['        '+x for x in CHILD[n]];c.n=1
            once=d.get('fire_only_once')=='yes' or days<0 or n in ONCE;f=f'MDAE_n_{i}';s=''
            cd=cond(d,cat);more=CHILDMORE.get(n,'');g={'old':' & !{MDAE_new_version = yes}','new':' & {MDAE_new_version = yes}'}.get(ver,'')
            # Save political power for the budget when a random reward is over a year away.
            if days > 365 and 'random_list' in natcomp.raw(d.get('remove_effect') or []):
                more+=' & any(t.service < 0.2 | t.bal >= 0)'
            s+=f'''    # {n}
    if !flag({f}){' & {'+cd+'}' if cd else ''} & !decision({n}){g}{more}:
        MDAE_zero!
        t.nat_pp := 0
        t.id := {i}
        t.cost := {p if isinstance(p,str) else f'{p:g}'}
'''+'\n'.join(L)+f'''
        MDAE_nat_judge!
'''
            if once:s+=f'''    elif decision({n}) & !flag({f}):
        set_country_flag = {f}
'''
            G.setdefault(allow(d,cat),[]).append(s)
            w=f'set_country_flag = {f}' if once else W_(f,max(days,0)+max(wait,0)+(1 if days>0 or wait>0 else 27))
            k=(n,once);gv=gives(d.get('complete_effect'))
            pay='' if p==0 else f'''        t.before := political_power - 1{'' if not gv else f' + {gv:g}'}
''';pay2='' if p==0 else '''        if political_power > t.before:
            add_political_power = mdt_pay
'''
            body=f'''    {{H}} t.nid == {i}{g}:
{pay}        activate_decision = {n}
{pay2}        {w}
        log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: took the special decision {n}"
'''
            act.setdefault(allow(d,cat),[]).append(body);names[i]=n
    return G,act,names
def W_(f,days):return f'set_country_flag = {{ flag = {f} days = {int(days)} value = 1 }}'
NAMES={}
def parts():
    G,A,N=make();NAMES.update(N);s='''
# ---- The special decisions of countries: everything Millennium Dawn offers as a decision that only changes the economy ----
# One decision is ready: how good is it? Political Power that it gives counts like Political Power that is saved
MDAE_nat_judge:
    if t.nat_pp < 0:
        t.cost -= t.nat_pp
    elif t.nat_pp > 0:
        t.gv += t.nat_pp*v.pp_worth*0.001
    if t.cost < 5:
        # costs no Political Power: if it is good and can be paid, it is done at once
        t.x := t.soft
        MDAE_money_worth!
        t.val := t.gv + t.ds*100*t.sig + t.dp*t.ppd - t.lump/t.gdp*15*t.lam
        t.y := treasury - v.reserve*0.5
        if t.val > §natmin§ & any(t.lump <= 0 | t.lump < t.y):
            if t.val > t.nat_best:
                t.nat_best := t.val
                t.nid := t.id
    else:
        t.val := t.gv + t.ds*100*t.sig + t.dp*t.ppd
        if t.lump <= 0 | 1 > 0:
            MDAE_judge!
'''.replace('''        t.val := t.gv + t.ds*100*t.sig + t.dp*t.ppd
        if t.lump <= 0 | 1 > 0:
            MDAE_judge!
''','''        MDAE_judge!
''' if not P['natq'] else '''        # Political Power can do better things later: what is worth much less than usual is left alone
        t.nat_keep := t.best
        t.nat_bar := max(t.best, v.pp_worth*§natq§)
        t.best := t.nat_bar
        MDAE_judge!
        if t.best == t.nat_bar:
            t.best := t.nat_keep
''').replace('t.lump <= 0 | t.lump < t.y','!{check_variable = { mdt_lump > 0 }} | t.lump < t.y')+'''
MDAE_try_nation:
    if !flag(MDAE_no_nation) & !mission(bankruptcy_incoming_collapse):
        MDAE_faction_worth!
        t.nat_lam := t.lam
        # 1000 points of construction, and one level less corruption
        t.nat_pt := t.cw*t.one/t.speed*0.685
        t.nat_cor := t.f_tax*0.03 + 0.04
        t.nat_best := 0
        t.nid := 0
        if {has_idea = child_soldiers}:
            MDAE_nat_child!
'''
    fn=child()
    for j,(al,L) in enumerate(G.items()):
        ind='        ';call=f'MDAE_nat_{j}!'
        s+=(f'{ind}if {{{al}}}:\n{ind}    {call}\n' if al else f'{ind}{call}\n');fn+=f'\nMDAE_nat_{j}:\n'+''.join(L)
    s+='''        if t.nid > 0:
            t.pay := 0
            MDAE_nat_do!
            ingame_update_setup!
'''
    do='''
# Carries one of them out. The game itself may or may not take the price when a script starts a decision, so that is looked at
MDAE_nat_do:
    v.last_action := t.nid
    v.nations += 1
'''
    for j,(al,L) in enumerate(A.items()):
        do+=(f'    if {{{al}}}:\n        MDAE_natdo_{j}!\n' if al else f'    MDAE_natdo_{j}!\n');fn+=f'\nMDAE_natdo_{j}:\n'+''.join(x.replace('{H}','if' if q==0 else 'elif') for q,x in enumerate(L))
    return s+do+fn
BUY_NAT='''    elif v.goal > 999:
        t.nid := v.goal
        MDAE_nat_do!
        t.done := 1
'''
if __name__=='__main__':
    t=parts();c=build(t);print(len(NAMES),'decisions in',len(c.split('\n')),'lines',len(c));print(collections.Counter(x.split(':')[0] for x in SKIPPED.values()))
    open(SP+'natpart.txt','w').write(c)
