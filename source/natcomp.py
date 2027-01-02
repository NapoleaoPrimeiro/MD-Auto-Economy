"""natcomp.py : writes, for a decision of Millennium Dawn, the lines that work out what it is worth (small language of dsl.py).
The effects of the decision are read from Millennium Dawn's own file: temporary variables are copied as they are, money, buildings, modifiers ... become numbers for MDAE_judge"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,glob,collections;sys.path.insert(0,HERE)
from pdx import parse
SP=HERE
# worth of +1.0 of a modifier in % of GDP per year (variables of the mod: see MDAE_read and MDAE_faction_worth)
W={'production_speed_buildings_factor':'t.f_spd','production_speed_industrial_complex_factor':'t.f_spd*0.3','production_speed_offices_factor':'t.f_spd*0.24','production_speed_infrastructure_factor':'t.f_spd*0.04',
'production_speed_internet_station_factor':'t.f_spd*0.05','production_speed_agriculture_district_factor':'t.f_spd*0.15','production_speed_fossil_powerplant_factor':'t.f_spd*0.04','production_speed_microchip_plant_factor':'t.f_spd*0.05','production_speed_arms_factory_factor':'t.f_spd*0.02',
'political_power_factor':'t.f_pow','political_power_gain':'t.ppd','political_power_cost':'t.ppd*-1','stability_factor':'t.sig*100','consumer_goods_factor':'t.f_goods*-1','tax_gain_multiplier_modifier':'t.f_tax','population_tax_income_multiplier_modifier':'t.f_ptax','corporate_tax_income_multiplier_modifier':'t.f_ctax',
'bureaucracy_cost_multiplier_modifier':'t.f_bur*-1','education_cost_multiplier_modifier':'t.f_edu*-1','social_cost_multiplier_modifier':'t.f_soc*-1','health_cost_multiplier_modifier':'t.f_care*-1 + t.f_soc','police_cost_multiplier_modifier':'security_gain*t.k*t.lam*-1','personnel_cost_multiplier_modifier':'t.army*t.k*t.lam*-1',
'productivity_growth_modifier':'t.pg','country_productivity_growth_modifier':'t.grow/t.cpg','research_speed_factor':'1.5','civilian_factories_productivity':'t.f_civ','offices_productivity':'t.f_off','agricolture_productivity_modifier':'t.f_agr','monthly_population':'0.35','migration_rate_value_factor':'0.05',
'interest_rate_multiplier_modifier':'v.debt_pct*t.lam*-0.01','resource_export_multiplier_modifier':'resources_percent*100*t.one','local_resources_factor':'0.4','local_resources_oil_factor':'0.3','energy_use_multiplier':'-1','pop_energy_use_multiplier':'-0.45','energy_use_modifier_civs':'-0.2','energy_use_modifier_offices':'-0.1',
'civ_facs_worker_requirement_modifier':'-0.6','offices_worker_requirement_modifier':'-0.9','total_workforce_modifier':'0.5','economic_cycles_cost_factor':'t.ppd*-0.3','econ_cycle_upg_cost_multiplier_modifier':'-0.1','investment_cost_modifier':'-0.1','receiving_investment_cost_modifier':'-0.1','corruption_cost_factor':'t.ppd*-0.1',
'expected_adm_modifier':'t.unrest*-1','expected_police_modifier':'t.unrest*-1','expected_education_modifier':'t.unrest*-1','expected_healthcare_modifier':'t.unrest*-1','expected_welfare_modifier':'t.unrest*-1','expected_mil_modifier':'t.unrest*-1','civilian_factory_use':'t.cw*-1','fuel_gain_factor':'0.3','tax_rate_change_multiplier_modifier':'t.ppd*-0.1','return_on_investment_modifier':'0.3'}
# construction points of a building and how well its GDP pays for them compared with a civilian factory
B={'infrastructure':(10000,.35),'internet_station':(5000,.8),'rail_terminal':(4000,.4),'fossil_powerplant':(9500,.35),'renewable_energy_infra':(50000,.1),'nuclear_reactor':(50000,.2),'energy_infrastructure':(33000,.1),'arms_factory':(6000,.3),'dockyard':(6000,.3),'offices':(13000,1.6),'industrial_complex':(20000,1.0),'agriculture_district':(8000,2.2),'microchip_plant':(20000,1.2),'composite_plant':(20000,.5),'synthetic_refinery':(20000,.3),'industrial_infrastructure':(36000,.1)}
FACT={}
def setup():
    import gen10f
    for i,c,_ in gen10f.FACT:FACT['change_'+i+'_opinion']=c
    FACT['change_the_wahabi_ulema_opinion']=FACT['change_wahabi_ulema_opinion']
QUIET={'log','custom_effect_tooltip','newline','sound_effect','unlock_decision_tooltip','ingame_update_setup','force_update_dynamic_modifier','add_tooltip','show_ideas_tooltip','custom_override_tooltip','play_song','hidden_trigger','update_money_dirty_variable','tooltip'}
NOWORTH={'add_war_support','add_command_power','add_manpower','army_experience','navy_experience','air_experience','set_country_flag','clr_country_flag','set_global_flag','clr_global_flag','set_state_flag','clr_state_flag','add_tech_bonus','update_police_effectiveness','change_domestic_influence_percentage','country_event','state_event','add_days_mission_timeout','build_railway','change_the_military_opinion','change_defense_industry_opinion','change_maritime_industry_opinion','change_wall_street_opinion','damage_building','clear_variable'}
INLINE={'one_random_industrial_complex','one_office_construction','one_random_infrastructure','one_state_industrial_complex','one_state_infrastructure','one_state_office_construction','one_random_arms_factory','two_random_industrial_complex','two_random_infrastructure','one_random_agriculture_district','one_random_fossil_powerplant','one_random_internet_station','two_anti_air'}
STATE=re.compile(r'(random|every)_\w*state\w*$|capital_scope$|^\d+$')
def nm(z):
    """variable name -> as the small language writes it"""
    return re.sub(r'^(global|GLOBAL)\.','g.',z)
def raw(b):
    """condition or effect block -> text on one line"""
    o=[]
    for k,op,v in b:
        if v is None:o.append(str(k))
        elif isinstance(v,list):o.append(f'{k} = {{ {raw(v)} }}')
        else:o.append(f'{k} {op} {v}')
    return ' '.join(o)
class Data:
    """ideas, dynamic modifiers, helper effects of one version of Millennium Dawn"""
    C={}
    def __new__(c,root):
        if root not in c.C:
            X=object.__new__(c);c.C[root]=X;X.root=root;X.I=X.ideas();X.V=collections.defaultdict(list);X.E={}
            for f in glob.glob(SP+root+'/common/dynamic_modifiers/*.txt'):
                for n,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
                    for a,_,z in b if isinstance(b,list) else ():
                        if isinstance(z,str) and not re.match(r'-?[\d.]+$',z):X.V[z].append((a,n))
            for f in glob.glob(SP+root+'/common/scripted_effects/*.txt'):
                for n,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
                    if isinstance(b,list):X.E[n]=b
        return c.C[root]
    def ideas(X):
        I={}
        for f in sorted(glob.glob(SP+X.root+'/common/ideas/*.txt')):
            for a,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
                if a!='ideas' or not isinstance(b,list):continue
                for c,_,x in b:
                    if isinstance(x,list):
                        for n,_,y in x:
                            if isinstance(y,list):I[n]={p:q for k,_,z in y if k=='modifier' and isinstance(z,list) for p,_,q in z if isinstance(q,str)}
        return I
class Comp:
    """one decision. X.out: lines; X.unknown: effects it does not understand; X.terms: True when anything of worth was found"""
    def __init__(X,root,d):
        X.D=Data(root);X.d=d;X.unknown=collections.Counter();X.vars=collections.Counter();X.n=0;X.uses=set()
        X.C=d.get('_C',{})
    def k(X,z):return f'{X.C[z[1:]]:g}' if isinstance(z,str) and z.startswith('@') and z[1:] in X.C else z
    def when(X,days):
        try:d=float(X.k(days))
        except (TypeError,ValueError):return '0.5*t.one'
        return f'{min(d/365,8):.4g}*t.one'
    def mods(X,M,ind,fac='1',neg=False):
        """worth of a set of modifiers; fac = share of the time they work"""
        o=[]
        for a,z in M.items():
            z=X.k(z)
            if a not in W:continue
            s='-' if neg else '+'
            if re.match(r'-?[\d.]+$',z):
                z=float(z)
                if neg:z=-z
                if abs(z)>1e-9:o.append(f'{ind}t.gv += ({W[a]})*{z:g}'+('' if fac=='1' else f'*({fac})'))
            else:o.append(f'{ind}t.gv {s}= ({W[a]})*{nm(z)}'+('' if fac=='1' else f'*({fac})'))
            X.n+=1
        return o
    def idea(X,i,ind,fac='1',neg=False):
        if i not in X.D.I:X.unknown['idea '+str(i)]+=1;return []
        return X.mods(X.D.I[i],ind,fac,neg)
    def walk(X,b,ind,w='1',depth=0,inside=''):
        o=[];last=None
        for p,(k,op,v) in enumerate(b):
            v=X.k(v) if isinstance(v,str) else v
            if k in QUIET or k in NOWORTH or k=='limit':continue
            if k in('if','else_if','else'):
                L=[x for a,_,x in v if a=='limit'];r=X.walk(v,ind+'    ',w,depth+1,inside)
                # an empty branch has to stay: the else after it depends on it
                head={'if':'if','else_if':'elif','else':'else'}[k]
                if head!='else':
                    if not L:X.unknown['if without limit']+=1;continue
                    c=raw(L[0]);o.append((f'{ind}{head} {{{c}}}:',k,bool(r)));
                else:o.append((f'{ind}else:',k,bool(r)))
                o+=r or [f'{ind}    t.z := 0'];continue
            if k=='hidden_effect' or k=='ROOT' or k=='THIS' or k=='effect_tooltip' and isinstance(v,list):
                if k!='effect_tooltip':o+=X.walk(v,ind,w,depth+1,inside)
                continue
            if k=='random_list':
                T=[(float(a),z) for a,_,z in v if re.match(r'[\d.]+$',str(a)) and isinstance(z,list)];s=sum(a for a,_ in T) or 1
                for a,z in T:o+=X.walk([q for q in z if q[0] not in('modifier',)],ind,f'{w}*{a/s:.3g}' if w!='1' else f'{a/s:.3g}',depth+1,inside)
                continue
            if STATE.match(str(k)) and isinstance(v,list):
                o+=X.walk([q for q in v if q[0] not in('limit','prioritize','random_select_amount')],ind,w,depth+1,'state');continue
            if k in('set_temp_variable','add_to_temp_variable','subtract_from_temp_variable','multiply_temp_variable','divide_temp_variable','clamp_temp_variable','round_temp_variable'):
                if inside=='state' and isinstance(v,list) and any(str(a) in('treasury_change',) for a,_,_ in v):X.unknown['money inside a state']+=1
                o.append(f'{ind}{k} = {{ {raw([(a,"=",X.k(z) if isinstance(z,str) else z) for a,_,z in v])} }}' if isinstance(v,list) else f'{ind}{k} = {v}');continue
            f='' if w=='1' else '*'+w
            if k=='modify_treasury_effect':o.append(f'{ind}t.lump -= treasury_change{f}');X.n+=1;continue
            if k=='GRE_pay_or_defer':o.append(f'{ind}t.lump += debt_change{f}');X.n+=1;continue
            if k=='modify_debt_effect':o.append(f'{ind}t.lump += debt_change{f}');X.n+=1;continue
            if k=='modify_international_investment_effect':o.append(f'{ind}t.lump -= int_investment_change*0.4{f}');continue
            if k=='add_stability':o.append(f'{ind}t.ds += {nm(v)}{f}' if isinstance(v,str) else '');X.n+=1;continue
            if k=='add_political_power':
                if isinstance(v,str):o.append(f'{ind}t.nat_pp += {nm(v)}{f}');X.n+=1
                else:X.unknown['add_political_power {}']+=1
                continue
            if k in FACT:o.append(f'{ind}t.gv += t.o_{FACT[k]}*temp_opinion{f}');X.n+=1;continue
            if k=='decrease_corruption':o.append(f'{ind}t.gv += t.nat_cor{f}');X.n+=1;continue
            if k=='increase_corruption':o.append(f'{ind}t.gv -= t.nat_cor{f}');X.n+=1;continue
            if k=='flat_productivity_change_effect':o.append(f'{ind}t.gv += temp_productivity_change/t.prod*100*t.one{f}');X.n+=1;continue
            if k=='add_hydroelectric_energy_production_effect':o.append(f'{ind}t.gv += electric_addition*3*t.nat_pt{f}');X.n+=1;continue
            if k=='add_extra_state_shared_building_slots':continue
            if k=='add_resource':
                m={a:z for a,_,z in v};
                try:o.append(f'{ind}t.gv += t.cw*{float(X.k(m["amount"]))*(.06 if m["type"]=="oil" else .03):.3g}{f}');X.n+=1
                except (KeyError,ValueError):pass
                continue
            if k=='add_building_construction':
                m={a:X.k(z) for a,_,z in v};t=m.get('type')
                if t in B and m.get('instant_build')=='yes':
                    try:n=float(m.get('level','1'))
                    except ValueError:n=1;X.unknown['building level '+str(m.get('level'))]+=1
                    c,q=B[t];o.append(f'{ind}t.gv += t.nat_pt*{n*c*q/1000:.4g}{f}');X.n+=1
                continue
            if k=='set_building_level':X.unknown[k]+=1;continue
            if k in('add_ideas','remove_ideas','add_timed_idea','swap_ideas'):
                L=[v] if isinstance(v,str) else [a for a,_,z in v if z is None] if k in('add_ideas','remove_ideas') else None
                if k=='add_timed_idea':
                    m={a:z for a,_,z in v};fac=X.when(m.get('days'));r=X.idea(m.get('idea'),ind+'    ',fac if w=='1' else f'{fac}*{w}')
                    if r:o+=[f'{ind}if !idea({m["idea"]}):']+r
                elif k=='swap_ideas':
                    m={a:z for a,_,z in v};o+=X.idea(m.get('add_idea'),ind,w)+X.idea(m.get('remove_idea'),ind,w,True)
                else:
                    for i in L:
                        r=X.idea(i,ind+'    ',w,k=='remove_ideas')
                        if r:o+=[f'{ind}if {"" if k=="remove_ideas" else "!"}idea({i}):']+r
                continue
            if k in('add_to_variable','subtract_from_variable') and isinstance(v,list):
                m=[(a,z) for a,_,z in v if a not in('tooltip','value','var') or a in('var',)];var=m[0][1] if m and m[0][0]=='var' else m[0][0] if m else None;val=next((z for a,_,z in v if a==('value' if m and m[0][0]=='var' else var)),None)
                if inside=='state':continue
                H=[a for a,n in X.D.V.get(var,())]
                if not H:X.vars[var]+=1;continue
                # a limit that follows: only the room that is left counts
                cl=next((x for a,_,x in b[p+1:p+4] if a=='clamp_variable' and any(z==var for _,_,z in x)),None)
                e='{ '+raw(val)+' }' if isinstance(val,list) else X.k(val);H=[a for a in H if a in W]
                if not H:continue
                o.append(f'{ind}set_temp_variable = {{ mdt_z = {e} }}')
                if k=='subtract_from_variable':o.append(f'{ind}t.z *= -1')
                if cl:
                    c={a:X.k(z) for a,_,z in cl};hi,lo=c.get('max'),c.get('min')
                    if hi is not None:o.append(f'{ind}t.y := {nm(hi)} - {nm(var)}');o.append(f'{ind}t.z := min(t.z, t.y)')
                    if lo is not None:o.append(f'{ind}t.y := {nm(lo)} - {nm(var)}');o.append(f'{ind}t.z := max(t.z, t.y)')
                for a in H:o.append(f'{ind}t.gv += ({W[a]})*t.z{f}');X.n+=1
                continue
            if k=='set_variable':
                m=[(a,z) for a,_,z in v if a!='tooltip']
                if inside!='state' and m:X.vars[m[0][1] if m[0][0]=='var' else m[0][0]]+=1
                continue
            if k in('clamp_variable','multiply_variable','round_variable','divide_variable'):continue
            if k in('add_dynamic_modifier','add_state_modifier','remove_dynamic_modifier'):X.uses.add(k);continue
            if k=='CONTROLLER' and isinstance(v,list):o+=X.walk(v,ind,w,depth+1,'');continue
            if k=='random' and isinstance(v,list):
                ch=next((z for a,_,z in v if a=='chance'),'50');ch=float(ch) if re.match(r'[\d.]+$',str(ch)) else 50
                o+=X.walk([q for q in v if q[0]!='chance'],ind,f'{w}*{ch/100:.3g}' if w!='1' else f'{ch/100:.3g}',depth+1,inside);continue
            if k in('state_flat_productivity_change_effect','remove_building','GRE_calculate_unified_debt','free_building_slots'):continue
            # a helper of Millennium Dawn: look inside, and only take it when everything in it is clear
            if k in X.D.E and depth<7 and v=='yes' and len(raw(X.D.E[k]))<9000:
                u0=dict(X.unknown);n0=X.n;v0=dict(X.vars);r=X.walk(X.D.E[k],ind,w,depth+2,inside);new=[q for q in X.unknown if X.unknown[q]>u0.get(q,0)]
                if not new:o+=r;continue
                X.unknown=collections.Counter(u0);X.n=n0;X.vars=collections.Counter(v0);X.unknown[f'{k}({",".join(new)[:60]})']+=1;continue
            if k=='NATMOD':o+=X.mods({a:z for a,_,z in v},ind,w);continue
            X.unknown[str(k)]+=1
        return X.tidy(o)
    def tidy(X,o):
        # if/else chains where no branch is worth anything go out
        r=[];i=0;L=[x for x in o if x!='']
        while i<len(L):
            if isinstance(L[i],tuple) and L[i][1]=='if':
                j=i+1;any_=L[i][2]
                while j<len(L):
                    if isinstance(L[j],tuple):
                        if L[j][1]=='if':break
                        any_|=L[j][2];j+=1
                    elif len(L[j])-len(L[j].lstrip())>len(L[i][0])-len(L[i][0].lstrip()):j+=1
                    else:break
                if any_:r+=[x[0] if isinstance(x,tuple) else x for x in L[i:j]]
                i=j
            else:r.append(L[i][0] if isinstance(L[i],tuple) else L[i]);i+=1
        return r
    def lines(X,ind='        '):
        d=X.d;days=d.get('days_remove',0);days=X.k(days) if isinstance(days,str) else days
        M={a:z for a,_,z in d.get('modifier',[]) if isinstance(z,str)};o=[]
        if M:
            # modifiers that work while the decision runs (-1 days: for good)
            o+=X.mods(M,ind,'1' if str(days)=='-1' else X.when(days or 0))
            if 'stability_weekly' in M:
                try:o.append(f'{ind}t.ds += {float(X.k(M["stability_weekly"]))*min(float(days),730)/7:.4g}');X.n+=1
                except ValueError:pass
        o+=X.walk(d.get('complete_effect') or [],ind)+X.walk(d.get('remove_effect') or [],ind)
        # A bundled project may set skip_payment and then immediately test its
        # opposite inside a scripted effect. This payment is unreachable. Do not
        # leave MD's payment switch in the caller's temporary scope while scoring.
        if sum(line.count('skip_payment') for line in o)==2:
            for i,line in enumerate(o[:-1]):
                if line!=ind+'set_temp_variable = { skip_payment = 1 }':continue
                if o[i+1]!=ind+'if {NOT = { check_variable = { skip_payment = 1 } }}:':continue
                end=i+2
                while end<len(o) and o[end].startswith(ind+'    '):end+=1
                if end==len(o) or not o[end].startswith((ind+'else',ind+'elif')):
                    del o[i:end]
                break
        # temporary variables that nothing uses afterwards are dead weight
        txt='\n'.join(o);r=[]
        for l in o:
            m=re.match(r'\s*\w+_temp_variable = \{ (?:var = )?(\w+)',l)
            if m and not m[1].startswith('mdt_') and len(re.findall(r'\b'+m[1]+r'\b',txt))==sum(len(re.findall(r'\b'+m[1]+r'\b',q)) for q in o if re.match(r'\s*\w+_temp_variable = \{ (?:var = )?'+m[1]+r'\b',q)):continue
            r.append(l)
        return r
def conditions(d,cat):
    """visible and available of the category and of the decision, as raw text"""
    o=[]
    for b in(cat.get('visible'),cat.get('available'),d.get('visible'),d.get('available'),d.get('custom_cost_trigger')):
        if isinstance(b,list) and b:o.append(raw(b))
    return ' '.join(o)
if __name__=='__main__':
    import json,natlist,aidec
    setup();root='md203';N,_=natlist.clean(root,True);S=collections.defaultdict(dict)
    for l in open('data/nat1.jsonl'):
        r=json.loads(l)
        for k,v in r.get('seen',{}).items():S[k][r['t']]=v
    u=collections.Counter();vv=collections.Counter();z=0;ok=0
    for n in S:
        c=Comp(root,N[n]['d']);L=c.lines();z+=not c.n;ok+=bool(c.n) and not c.unknown
        for k in c.unknown:u[k]+=1
        for k in c.vars:vv[k]+=1
        if len(sys.argv)>1 and re.search(sys.argv[1],n):print('\n'+n,S[n],dict(c.unknown),dict(c.vars));print('\n'.join(L))
    print(len(S),'seen; nothing of worth',z,'; fully understood',ok);print('unknown',u.most_common(60));print('variables',vv.most_common(60))
