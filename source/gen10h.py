"""Part H: which national focus helps the economy most. data/foclist.json holds for every focus tree of Millennium Dawn 2.0.3 the order found in the simulator (flist.py);
data/foclist21.json holds the same for the trees that look different in 2.1. The first focus of the list that can be started is named in the panel and shines in the focus tree.
Advice only: the game gives mods no way to start a focus. Names that only one of the two versions knows are asked for while the game runs (vers.py), so neither version writes an error"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import json,os,re,sys
import collections
SP=HERE
sys.path.insert(0,SP)
import focusdata,focsafe,focussim,vers
from dsl import P as PAR
WRAP=('custom_trigger_tooltip','custom_override_tooltip','hidden_trigger')
def clean(b,top=True):
    """conditions without their texts: nobody sees them here"""
    o=[]
    for k,op,v in b:
        if k=='tooltip':continue
        if k in WRAP and isinstance(v,list):
            z=clean(v,top)
            if top:o+=z
            elif len(z)==1:o+=z
            else:o.append(('AND','=',z))
        elif isinstance(v,list):o.append((k,op,clean(v,k in('AND','limit'))))
        else:o.append((k,op,v))
    return o
def text(b,c,ind):
    """conditions as game script again; the constants of the file (@name) are filled in"""
    o=[];t='\t'*ind
    for k,op,v in b:
        if k is None and isinstance(v,list):o.append(t+'{ '+' '.join(x.strip() for x in text(v,c,0).split('\n'))+' }')
        elif op is None:o.append(t+c.get(k,k))
        elif isinstance(v,list):
            z=text(v,c,ind+1);o.append(f'{t}{k} {op} {{\n{z}\n{t}}}' if z else f'{t}{k} {op} {{ }}')
        else:
            v=c.get(v,v);o.append(f'{t}{k} {op} '+(f'"{v}"' if any(x in v for x in ' []?|') or v=='' else v))
    return '\n'.join(o)
def skip(i):return 'MDAE_skip_'+re.sub(r'\W','_',i)   # a dot or a minus in the name of a flag could be read as something else
def cond(i,X,mx,root):
    """every statement of the conditions as one text; all of them must be true"""
    x=X[i];o=[f'NOT = {{ has_country_flag = {skip(i)} }}',f'NOT = {{ has_completed_focus = {i} }}',f'NOT = {{ focus_progress = {{ focus = {i} progress > 0 }} }}']
    for g in x['pre']:
        g=[q for q in g if q]
        if not g:continue
        z=[f'has_completed_focus = {q}' for q in g]+[f'focus_progress = {{ focus = {q} progress > 0 }}' for q in g]
        o.append('OR = { '+' '.join(z)+' }')
    o+=[f'NOT = {{ has_completed_focus = {q} }}' for q in sorted(mx.get(i,()))]
    for z in x['br']+([x['av']] if isinstance(x['av'],list) else []):
        o+=[text([s],x['c'],0) for s in clean(z)]
    # many focuses cost a fixed number of billions: nothing for a big country, years of income for a small island. They come when the economy is big enough (see MDAE_focus_advice)
    p=focsafe.price(x['rw'],root) if PAR['fmax'] else 0
    if p>0:
        g=worth(x['rw'],root) if PAR['fjob'] else 0;z=f'check_variable = {{ mdt_f_gdp > {round(p/PAR["fmax"],2):g} }}'
        # the focus puts up a factory, an office or a farm: see MDAE_focus_advice for the two other ways in
        if g>=JB[0]:z=f'OR = {{ {z} check_variable = {{ mdt_f_u > {max(round(p/g*PAR["fjobc"],3),.001):g} }} check_variable = {{ mdt_f_a{max(k for k,b in enumerate(JB) if b<=g)} > {p:g} }} }}'
        o.append(z)
    # a focus that takes Political Power waits until the country has it: below zero nothing else can be paid, not even the way out of a crisis
    n=-ppcost(x['rw']) if PAR['fppc'] else 0
    if n>0:o.append(f'has_political_power > {round(n)}')
    return [s for k,s in enumerate(o) if s.strip() and s not in o[:k]]
def ppcost(b):
    """Political Power that a reward gives (or takes) at once; of several branches the one that takes most counts"""
    s=0.0
    for k,_,v in b:
        if k=='add_political_power' and isinstance(v,str):
            try:s+=float(v)
            except ValueError:pass
        elif isinstance(v,list) and k in('if','else','else_if','hidden_effect'):s+=min(0,ppcost(v)) if k!='hidden_effect' else ppcost(v)
    return s
def openers():
    """data/openers.json: focuses at the end of a list that bring little themselves but open others for the economy, read by hand; ! = also a political choice"""
    return js('openers.json') if PAR['opn'] else {}
def party(i):return '\t\tset_variable = { MDAE_focus_party = 1 }\n' if focsafe.party(i) or any('!'+i in l for l in openers().values()) else ''
class Ver:
    def __init__(V,root):
        V.root=root
        V.T,V.X=focusdata.load(SP+root);V.T={t['id']:t for t in V.T};V.E=focussim.evindex(SP+root);V.W=vers.words(SP+root);V.mx={}
        for i,x in V.X.items():
            for j in x['mx']:V.mx.setdefault(i,set()).add(j);V.mx.setdefault(j,set()).add(i)
    def ok(V,i):return i in V.X and not focsafe.why(V.X[i],V.E,i)   # nothing that starts a war, gives land away, changes the government or is about religion, rights and repression
    def knows(V,s):
        # A texture filename can still contain the old tech name after a rename.
        foreign = vers.TECH if V.root == 'md' else vers.TECH.values()
        if any(name in foreign for name in re.findall(r'\bhas_tech\s*=\s*(\w+)',s)):
            return False
        return all(w in V.W or w[:4]=='MDAE' for w in re.findall(r'\w+',s))
def js(n):return json.load(open(SP+'data/'+n)) if os.path.exists(SP+'data/'+n) else {}
def plan(C={}):
    """[(number of the tree, tree, version, [(number, focus, version)])], version = both, old or new: every focus has a plain number (tree x 1000 + place in the list), so the mod needs no tokens"""
    if C:return C['P'],C['A'],C['B']
    A,B=Ver('md203'),Ver('md');L,N=js('foclist.json'),js('foclist21.json');P=[];n=0;cut=0
    for t in sorted(set(L)|set(N)):
        a=[i for i in L.get(t,[]) if A.ok(i)];cut+=len(L.get(t,[]))-len(a)
        b=[i for i in N.get(t,L.get(t,[])) if B.ok(i)] if t in B.T else []
        O=[i.strip('!') for i in openers().get(t,[])]
        a+=[i for i in O if i not in a and A.ok(i)];b+=[i for i in O if i not in b and B.ok(i)] if b else []
        if t in N and t in L or t not in A.T:R=[('old',[(i,'old') for i in a]),('new',[(i,'new') for i in b])]
        else:R=[('both' if t in B.T else 'old',[(i,'both' if i in b else 'old') for i in a])]
        for v,l in R:
            if l:n+=1;P.append((n,t,v,[(n*1000+k+1,i,u) for k,(i,u) in enumerate(l)]))
    assert all(len(l)<999 for *_,l in P)
    if cut:print(cut,'focuses left out: politics or war')
    C.update(P=P,A=A,B=B);return P,A,B
def tabs(s,k):return '\n'.join('\t'*k+z for z in s.split('\n'))
OLD='NOT = { MDAE_new_version = yes }';NEW='MDAE_new_version = yes'
def late(L,V):
    """statements; as a block the game reads only while it runs when the other version V does not know a name in them"""
    if all(V.knows(s) for s in L):return '\n'.join(L)
    return 'meta_trigger = {\n\ttext = {\n\t\talways = [Y]\n'+tabs('\n'.join(L),2)+'\n\t}\n\tY = "yes"\n}'
def limit(i,u,A,B):
    a=cond(i,A.X,A.mx,A.root) if u!='new' else None;b=cond(i,B.X,B.mx,B.root) if u!='old' else None
    if u=='old':return late(a,B)
    if u=='new':return late(b,A)
    both=[s for s in a if s in b];a=[s for s in a if s not in both];b=[s for s in b if s not in both]
    if a or b:both.append('OR = {\n\tAND = {\n\t\t'+OLD+('\n'+tabs(late(a,B),2) if a else '')+'\n\t}\n\tAND = {\n\t\t'+NEW+('\n'+tabs(late(b,A),2) if b else '')+'\n\t}\n}')
    return '\n'.join(both)
def shine(i,what,A,B):
    if A.knows(i) and B.knows(i):return f'{what} = {i}'
    return f'meta_effect = {{ text = {{ {what} = [N] }} N = "{i}" }}'
def key(t,v):return t+('_new' if v=='new' else '')
def tree_script(name,L,A,B):
    s=f'# {name}\nMDAE_focus_{name} = {{\n';first=True
    for nr,i,u in L:
        s+=f'\t{"if" if first else "else_if"} = {{\n\t\tlimit = {{\n{tabs(limit(i,u,A,B),3)}\n\t\t}}\n\t\tset_variable = {{ MDAE_focus = {nr} }}\n{party(i)}\t}}\n';first=False
    s+='}\n'
    # what the number stands for, one line for each focus
    for what,do in(('light',lambda i:shine(i,'activate_shine_on_focus',A,B)),('dark',lambda i:shine(i,'deactivate_shine_on_focus',A,B)),('skip',lambda i:f'set_country_flag = {{ flag = {skip(i)} value = 1 days = 730 }}')):
        s+=f'MDAE_focus_{what}_{name} = {{\n'
        for k,(nr,i,u) in enumerate(L):s+=f'\t{"else_if" if k else "if"} = {{ limit = {{ check_variable = {{ MDAE_focus_nr = {nr} }} }} {do(i)} }}\n'
        s+='}\n'
    return s
def uses(t,v,A,B):
    """condition: the country has this tree, and the version fits"""
    s=f'has_focus_tree = {t}'
    if v=='both':return s
    return (OLD if v=='old' else NEW)+' '+(s if A.knows(t) and B.knows(t) else f'meta_trigger = {{ text = {{ has_focus_tree = [N] }} N = "{t}" }}')
# GDP in billions that one building brings at the world's best productivity (Millennium Dawn's own numbers, without bonuses)
JW=dict(industrial_complex=17.5,offices=50,agriculture_district=25,microchip_plant=32,composite_plant=28,synthetic_refinery=10,internet_station=3.5,fossil_powerplant=1.7,renewable_energy_infra=2,arms_factory=1.5,dockyard=1.5)
JB=(10,17.5,25,35,50,100)
def builds(b,root,deep=0):
    """number of buildings of every kind a reward puts up at once; of several branches the best one counts"""
    E=focsafe.scripted(root);C=collections.Counter();alt=[]
    for k,o,v in b:
        if k=='add_building_construction' and isinstance(v,list):
            d={a:z for a,_,z in v}
            try:n=float(d.get('level',1))
            except (ValueError,TypeError):n=1
            C[d.get('type')]+=n
        elif isinstance(v,list):
            if k in('if','else_if','else','random_list') or re.fullmatch(r'\d+',str(k)):alt.append(builds(v,root,deep))
            else:C+=builds(v,root,deep)
        elif v=='yes' and k in E and deep<5:C+=builds(E[k] if isinstance(E[k],list) else E[k][0],root,deep+1)
    if alt:C+=max(alt,key=lambda c:sum(JW.get(q,0)*n for q,n in c.items()))
    return C
def worth(b,root):return sum(JW.get(k,0)*n for k,n in builds(b,root).items())
def fjob():
    """what a focus may cost while many people have no job"""
    C,K,Q,F=PAR['fjobc'],PAR['fjobk'],PAR['fjobp'],PAR['fmax'];return f'''	# Where many people have no job (enough for a fifth of a factory) a new factory brings more than its share of a big economy, so a focus with a factory, an office or a farm may cost more:
	# either its GDP is worth {C*100:.0f}% of the price (mdt_f_u: GDP per point of worth), or the debt stays below {K*100:.0f}% of the new GDP (mdt_f_a0 to mdt_f_a{len(JB)-1}, by the size of what is built).
	# Everything else may cost {Q*100:.0f}% of the GDP then. Small islands have no people to spare
	set_temp_variable = {{ mdt_f_u = 0 }}
'''+''.join(f'	set_temp_variable = {{ mdt_f_a{k} = 0 }}\n' for k in range(len(JB)))+f'''	set_temp_variable = {{ mdt_x = total_unemployed }}
	multiply_temp_variable = {{ mdt_x = 1000 }}
'''+(f'''	if = {{
		limit = {{ has_variable = MDAE_open_work }}
		set_temp_variable = {{ mdt_y = {{ value = MDAE_open_work multiply = {PAR['fjobo']:g} }} }}
		subtract_from_temp_variable = {{ mdt_x = mdt_y }}
	}}
''' if PAR['fjobo'] else '''	# what a focus puts up is there at once; orders of a country with one or two factories take years, so the people they need do not count
''')+f'''	set_temp_variable = {{ mdt_y = {{ value = workers_per_civ_fac_display max = 1 }} }}
	divide_temp_variable = {{ mdt_x = mdt_y }}
	if = {{
		limit = {{ check_variable = {{ mdt_x > {PAR['fjobt']:g} }} }}
		set_temp_variable = {{ mdt_y = {{ value = gdp_total multiply = {Q/F:.4g} }} }}
		set_temp_variable = {{ mdt_f_gdp = {{ value = mdt_f_gdp max = mdt_y }} }}
		set_temp_variable = {{ mdt_x = {{ value = mdt_x min = 1 }} }}
		set_temp_variable = {{ mdt_f_u = {{ value = overall_productivity max = 50 }} }}
		set_temp_variable = {{ mdt_y = {{ value = global.productivity_center max = 1000 }} }}
		divide_temp_variable = {{ mdt_f_u = mdt_y }}
		multiply_temp_variable = {{ mdt_f_u = mdt_x }}
		set_temp_variable = {{ mdt_x = {{ value = gdp_total multiply = {K:g} subtract = debt }} }}
'''+''.join(f'		set_temp_variable = {{ mdt_f_a{k} = {{ value = mdt_f_u multiply = {b*K:g} add = mdt_x }} }}\n' for k,b in enumerate(JB))+'''	}
'''
def fgdp():
    F=PAR['fmax'];s=f'''	# A focus that costs a fixed number of billions waits until the economy is big enough for it ({F*100:.0f}% of the GDP at most).
	# Where many people have no job (enough for a fifth of a factory), no price is too high: the first factories and farms multiply such an economy. Small islands have no people to spare
	set_temp_variable = {{ mdt_f_gdp = gdp_total }}
'''
    D=PAR['g_fdeb']
    if D:s+=f'''	# With the goal "fastest growth" the debt must stay below {D*100:.0f}% of the GDP afterwards: that brings the financial collapses of small countries down by almost half and costs hardly any growth. Prices below 2% of the GDP never matter
	if = {{
		limit = {{ check_variable = {{ MDAE_mode = 1 }} }}
		set_temp_variable = {{ mdt_x = gdp_total }}
'''+('' if D==1 else f'''		multiply_temp_variable = {{ mdt_x = {D:g} }}
''')+f'''		subtract_from_temp_variable = {{ mdt_x = debt }}
		multiply_temp_variable = {{ mdt_x = {1/F:.4g} }}
		set_temp_variable = {{ mdt_f_gdp = {{ value = mdt_f_gdp min = mdt_x }} }}
		set_temp_variable = {{ mdt_x = {{ value = gdp_total multiply = {.02/F:.4g} }} }}
		set_temp_variable = {{ mdt_f_gdp = {{ value = mdt_f_gdp max = mdt_x }} }}
	}}
'''
    if PAR['fjob']:return s.replace('''	# Where many people have no job (enough for a fifth of a factory), no price is too high: the first factories and farms multiply such an economy. Small islands have no people to spare
''','')+fjob()
    return s+'''	set_temp_variable = { mdt_x = total_unemployed }
	multiply_temp_variable = { mdt_x = 1000 }
	if = {
		limit = { has_variable = MDAE_open_work }
		subtract_from_temp_variable = { mdt_x = MDAE_open_work }
	}
	multiply_temp_variable = { mdt_x = 5 }
	if = {
		limit = { check_variable = { mdt_x > workers_per_civ_fac_display } }
		set_temp_variable = { mdt_f_gdp = 100000 }
	}
'''
def _script():
    P,A,B=plan();s='''# Auto Economy for Millennium Dawn: national focuses that help the economy most, one list for every focus tree.
# The order was found with the simulator. The first focus of the list that can be started (or continued with) is the advice.
# Every focus has a number: number of the tree x 1000 + place in the list.

# Finds the next focus and lets it shine in the focus tree
MDAE_focus_advice = {
	set_variable = { MDAE_focus = 0 }
	set_variable = { MDAE_focus_party = 0 }
'''+(fgdp() if PAR['fmax'] else '')+'''	if = {
		limit = {
			NOT = { has_variable = MDAE_focus_lit }
		}
		set_variable = { MDAE_focus_lit = 0 }
	}
'''
    f=True
    if PAR['fpause']:s+='''	# a country with hardly any Political Power needs it to get out of debt: every national focus costs one point a day
	if = {
		limit = { has_country_flag = MDAE_pp_first }
		set_variable = { MDAE_focus = 0 }
	}
''';f=False
    for k,t,v,l in P:
        s+=f'\t{"if" if f else "else_if"} = {{\n\t\tlimit = {{ {uses(t,v,A,B)} }}\n\t\tMDAE_focus_{key(t,v)} = yes\n\t}}\n';f=False
    s+='''	if = {
		limit = {
			NOT = { check_variable = { MDAE_focus = MDAE_focus_lit } }
		}
		set_temp_variable = { MDAE_focus_nr = MDAE_focus_lit }
		set_temp_variable = { MDAE_focus_do = 2 }
		MDAE_focus_act = yes
		set_temp_variable = { MDAE_focus_nr = MDAE_focus }
		set_temp_variable = { MDAE_focus_do = 1 }
		MDAE_focus_act = yes
		set_variable = { MDAE_focus_lit = MDAE_focus }
	}
}

# The player does not want this focus: it is left out for two years
MDAE_focus_skip = {
	if = {
		limit = { has_variable = MDAE_focus }
		set_temp_variable = { MDAE_focus_nr = MDAE_focus }
		set_temp_variable = { MDAE_focus_do = 3 }
		MDAE_focus_act = yes
	}
	MDAE_focus_advice = yes
}

# The mod is switched off: nothing shines any more
MDAE_focus_off = {
	if = {
		limit = { has_variable = MDAE_focus_lit }
		set_temp_variable = { MDAE_focus_nr = MDAE_focus_lit }
		set_temp_variable = { MDAE_focus_do = 2 }
		MDAE_focus_act = yes
	}
	set_variable = { MDAE_focus_lit = 0 }
	set_variable = { MDAE_focus = 0 }
	set_variable = { MDAE_focus_party = 0 }
}

# Does something with focus number MDAE_focus_nr: 1 = let it shine, 2 = stop that, 3 = leave it out for two years.
# Nothing happens when the country has changed to another focus tree since
MDAE_focus_act = {
'''
    f=True
    for k,t,v,l in P:
        s+=f'\t{"if" if f else "else_if"} = {{\n\t\tlimit = {{ {uses(t,v,A,B)} check_variable = {{ MDAE_focus_nr > {k*1000} }} check_variable = {{ MDAE_focus_nr < {k*1000+1000} }} }}\n'+''.join(f'\t\t{w} = {{\n{l}\t\t\tMDAE_focus_{q}_{key(t,v)} = yes\n\t\t}}\n' for w,l,q in(('if','\t\t\tlimit = { check_variable = { MDAE_focus_do = 1 } }\n','light'),('else_if','\t\t\tlimit = { check_variable = { MDAE_focus_do = 2 } }\n','dark'),('else','','skip')))+'\t}\n';f=False
    s+='}\n\n'
    for k,t,v,l in P:s+=tree_script(key(t,v),l,A,B)+'\n'
    return s
def _names():
    """for the texts: [(tree, first number, last number, [(number, focus)])]"""
    return [(key(t,v),l[0][0],l[-1][0],[(n,i) for n,i,_ in l]) for _,t,v,l in plan()[0]]
def cached(C={}):
    """names and script; both only depend on the files below, so they are kept until one of these changes"""
    if C:return C
    import hashlib,pickle
    h=hashlib.sha1()
    for f in('gen10h.py','dsl.py','focsafe.py','focussim.py','focusdata.py','focusx.py','vers.py','pdx.py','data/foclist.json','data/foclist21.json','data/openers.json'):h.update(open(SP+f,'rb').read() if os.path.exists(SP+f) else b'-')
    # and on the newest developers' files, which change under the same name
    import subprocess
    h.update(subprocess.run(['git','-C',SP+'md','rev-parse','HEAD'],capture_output=True).stdout)
    h.update(repr(sorted(PAR.items(),key=lambda k:k[0])).encode())   # every setting: one that was missing here once left an old script in new builds
    f=SP+f'data/cache_foc_{h.hexdigest()[:16]}.pkl'
    if os.path.exists(f):C.update(pickle.load(open(f,'rb')))
    else:
        C.update(names=_names(),script=_script());t=f'{f}.{os.getpid()}';pickle.dump(dict(C),open(t,'wb'));os.replace(t,f)
    return C
def names():return cached()['names']
def script():return cached()['script']
if __name__=='__main__':
    s=script();P,A,B=plan();print(len(P),'lists,',sum(len(l) for *_,l in P),'focuses,',len(s.split('\n')),'lines,',s.count('meta_trigger'),'blocks read at run time')
    for k,t,v,l in P:print(k,t,v,len(l),'only in 2.0.3:',[i for _,i,u in l if u=='old'][:6],'asked for at run time:',sum('meta_trigger' in limit(i,u,A,B) for _,i,u in l))
