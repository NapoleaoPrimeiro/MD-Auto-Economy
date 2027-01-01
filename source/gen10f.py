"""Part F: the internal factions (small businesses, unions, bankers ...) and how many workers the civilian factories keep"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from gen10b import *
import sys
sys.path.insert(0,HERE)
from pdx import parse
SRC=HERE+'md203/common/decisions/Internal Factions.txt'
# idea of the faction, short code, what ONE point of its opinion is worth (Millennium Dawn's numbers from 00_internal_faction_effects.txt)
S='t.f_sta';P1='t.f_pow'
FACT=[('small_medium_business_owners','smb',f't.f_spd*0.00105 + t.f_goods*0.002 + {S}*0.2 + t.f_ctax*0.004*civil_fac_percent + t.f_civ*0.003'),
('international_bankers','ban','t.f_spd*0.00105 + t.f_ctax*0.003*office_fac_percent + resources_percent*0.2*t.one'),
('fossil_fuel_industry','oil','resources_percent*0.4*t.one'),
('industrial_conglomerates','con','t.f_spd*0.0003 + t.f_ctax*0.004*civil_fac_percent + resources_percent*0.2*t.one'),
('oligarchs','oli','t.f_spd*0.00105 + resources_percent*0.4*t.one'),
('labour_unions','lab',f'{P1}*0.005 + t.f_care*0.003'),
('landowners','lan',f't.f_spd*0.00105 + resources_percent*0.3*t.one + t.f_ctax*0.003*office_fac_percent + {P1}*0.003'),
('farmers','far','t.f_goods*0.002 + t.f_spd*0.00045 + t.f_agr*0.003'),
('communist_cadres','com','t.f_goods*0.001 + t.f_bur*0.003'),
('the_priesthood','pri',f'{S}*0.3 + {P1}*0.006 + t.f_edu*0.002'),
('the_ulema','ule',f'{S}*0.3 + {P1}*0.006 + t.f_edu*0.002'),
('the_clergy','cle',f'{S}*0.3 + {P1}*0.006 + t.f_edu*0.002'),
('wahabi_ulema','wah',f'{S}*0.3 + {P1}*0.006 + t.f_edu*0.002'),
('the_donju','don',f't.f_spd*0.00135 + {S}*0.3 + t.f_goods*0.001'),
('chaebols','cha','t.f_spd*0.00135 + resources_percent*0.3*t.one')]
# move, decision, name in the log, value of what it does while it runs (per year, before the number of days is counted), money at once in % of GDP
DEC=[(120,'issue_government_bonds_decision','issued government bonds',f'{S}*2 - v.debt_pct*0.0025*t.lam'),
(121,'attract_foreign_investment_decision','ran a campaign for foreign investors','t.f_tax*0.03'),
(122,'subsidize_small_business_owners_decision','supported small businesses','t.f_ctax*-0.04'),
(123,'raise_wages_small_medium_business_owners_decision','raised wages in small businesses','t.f_soc*-0.05'),
(124,'raise_wages_labour_unions_decision','raised wages with the labour unions','0'),
(125,'infrastructure_investment_programme_decision','ran an investment programme with the conglomerates','t.f_civ*0.05 + t.f_off*0.03 - t.f_ctax*0.02'),
(126,'cut_taxes_industry_decision','cut taxes for the industry','t.f_ctax*-0.05'),
(127,'cut_taxes_on_the_rich_decision','cut taxes for the rich','t.f_ptax*-0.05'),
(128,'encourage_additional_resource_production_decision','encouraged more resource production','resources_percent*15*t.one - t.f_ctax*0.05'),
(129,'agricultural_subsidies_decision','supported the farmers','t.f_agr*0.08'),
(130,'rural_infrastructure_fund_decision','paid for better roads and wells in the country','0'),
(131,'encourage_religion_in_the_government_decision','brought religion closer to the government',f'{S}*0.4'),
(132,'encourage_further_party_propaganda','ran party propaganda','0'),
(133,'fund_religious_schools_decision','paid for religious schools',f'{S}*2')]
CODE={'change_'+i+'_opinion':(i,c) for i,c,_ in FACT};CODE['change_the_wahabi_ulema_opinion']=CODE['change_wahabi_ulema_opinion']
def read():
    out={}
    for k,_,b in parse(open(SRC,encoding='utf-8-sig',errors='replace').read()):
        for n,_,x in b if isinstance(b,list) else ():
            if not isinstance(x,list):continue
            d={a:z for a,_,z in x};op={};cash=0.0;late=set()
            for part in('complete_effect','remove_effect'):
                cur=0.0;t=0.0
                for a,_,z in d.get(part,[]):
                    if a=='set_temp_variable':
                        q,_,w=z[0]
                        if q=='temp_opinion':cur=float(w)
                    elif a=='multiply_temp_variable' and z[0][0]=='treasury_change':t=float(z[0][2])
                    elif a=='modify_treasury_effect':cash+=t
                    elif a in CODE:op[CODE[a][0]]=cur;(late.add(CODE[a][0]) if part=='remove_effect' else None)
            ids=[]
            def walk(l):
                for a,_,z in l:
                    if a=='has_idea':ids.append(z)
                    elif a in('OR','AND') and isinstance(z,list):walk(z)
            walk(d.get('visible',[]))
            out[n]=dict(cost=int(float(d.get('cost',0))),days=int(float(d.get('days_remove',0))),wait=int(float(d.get('days_re_enable',0))),op=op,cash=cash,late=late,ids=ids)
    return out
D=read();C={i:c for i,c,_ in FACT}
FNAMES={120:('Government bonds','Títulos do governo'),121:('A campaign for foreign investors','Uma campanha para atrair investidores'),122:('Support for small businesses','Apoio a pequenas empresas'),
123:('Higher wages in small businesses','Salários maiores em pequenas empresas'),124:('Higher wages with the unions','Salários maiores com os sindicatos'),125:('An investment programme with big industry','Um programa de investimento com a grande indústria'),
126:('Tax cuts for the industry','Corte de impostos para a indústria'),127:('Tax cuts for the rich','Corte de impostos para os ricos'),128:('More resource production','Mais produção de recursos'),
129:('Support for the farmers','Apoio aos agricultores'),130:('A fund for the countryside','Um fundo para o campo'),131:('Religion closer to the government','Religião mais perto do governo'),
132:('Party propaganda','Propaganda do partido'),134:('Fewer workers in offices','Menos trabalhadores nos escritórios'),135:('More workers in offices','Mais trabalhadores nos escritórios'),136:('Fewer workers on farms','Menos trabalhadores nas fazendas'),137:('More workers on farms','Mais trabalhadores nas fazendas'),133:('Religious schools','Escolas religiosas'),138:('Fewer workers in civilian factories','Menos trabalhadores nas fábricas civis'),146:('The next step out of the lost decade','O próximo passo para sair da década perdida'),141:('Direct household support','Apoio direto às famílias'),142:('A temporary consumption tax cut','Um corte temporário do imposto sobre consumo'),143:('Public investment','Investimento público'),144:('Support for durable goods','Apoio aos bens duráveis'),145:('Wage negotiations','Negociações salariais'),139:('More workers in civilian factories','Mais trabalhadores nas fábricas civis')}
TRY_FAC='''
# Internal factions: every point of opinion above 50 makes a bonus bigger, every point below makes a malus.
# Above 50 it fades every month (0.5 by default), so a point is worth the more the longer it lasts.
MDAE_faction_worth:
    t.x := t.soft
    MDAE_money_worth!
    # what +100% of each thing is worth, in % of GDP per year
    t.f_spd := t.bg/t.speed
    t.f_goods := t.fac*corporate_tax_rate*0.015*t.cw
    t.f_sta := t.sig
    t.f_pow := political_power_daily/max(mod.political_power_factor + 1, 0.3)*t.ppd
    t.f_ctax := corporate_tax*t.k*t.lam
    t.f_ptax := population_tax*t.k*t.lam
    t.f_tax := tax_gain*t.k*t.lam
    t.f_soc := welfare_gain*t.k*t.lam
    t.f_care := (health_gain + welfare_gain)*t.k*t.lam
    t.f_bur := bureaucracy_gain*t.k*t.lam
    t.f_edu := education_gain*t.k*t.lam
    t.f_civ := civil_fac_percent*100*t.one*20/max(mod.civilian_factories_productivity*20 + 17.5, 5)
    t.f_off := office_fac_percent*100*t.one/max(mod.offices_productivity + 1, 0.3)
    t.f_agr := agriculture_district_fac_percent*100*t.one/max(mod.agricolture_productivity_modifier + 1, 0.3)
    t.f_rate := max(g.monthly_internal_faction_tick_rate, 0.02)
'''+''.join(f'''    t.o_{c} := 0
    if idea({i}):
        t.f_life := (max({i}_opinion - 50, 0) + 2.5)/t.f_rate/12
        if {i}_opinion < 50:
            t.f_life := t.h
        t.f_life := min(t.f_life/t.h, 1)
        t.o_{c} := ({e})*t.f_life*§facw§
        if {i}_opinion > 97:
            t.o_{c} := 0
''' for i,c,e in FACT)+'''
MDAE_try_factions:
    # Australia does not get these decisions
    if !mission(bankruptcy_incoming_collapse) & !{tag = AST}:
        MDAE_faction_worth!
'''
for i,n,lab,val in DEC:
    d=D[n];vis=' | '.join(f'idea({x})' for x in d['ids'] if x in C);assert vis,n
    if '|' in vis:vis=f'any({vis})'
    cash=' & t.cash > 0.5' if d['cash']<0 else ''
    op=' + '.join(f't.o_{C[f]}*{x:g}' for f,x in d['op'].items() if f in C)
    TRY_FAC+=f'''        if {vis} & !flag(MDAE_f_{i}) & !decision({n}){cash}:
            MDAE_zero!
            t.id := {i}
            t.cost := {d['cost']}
            t.gv := ({val})*{max(d['days'],1 if val!='0' else 0)/365:.4f}/t.h
            t.gv += {op}
            {f"t.lump := t.gdp*{-d['cash']:g}" if d['cash'] else ''}
            MDAE_judge!
'''.replace('            \n','')
BUY_FAC=''
for i,n,lab,val in DEC:
    d=D[n];late=[f for f in d['op'] if f in C and f not in d['late'] and f in d['ids']]
    BUY_FAC+=f'''    elif v.goal == {i}:
        MDAE_start_{i}!
        t.done := 1
        {LOG(lab)}
'''
# The effect that starts a decision should do the same as a click but leaves the price out. Whatever a game version does not do is made up for here.
START_FAC='\n# Starts a decision of an internal faction and pays its price\n'
for i,n,lab,val in DEC:
    d=D[n]
    START_FAC+=f'''MDAE_start_{i}:
    t.before := political_power - 1
    activate_decision = {n}
    if political_power > t.before:
        add_political_power = mdt_pay
    {W(f'MDAE_f_{i}',d['days']+d['wait']+1)}
'''
STAFF='''
# Millennium Dawn hands workers out in a fixed order: civilian factories first, then offices, farms, chip plants ... and health last.
# When people run out, the last ones in the line may bring more GDP per person than a civilian factory, but every worker who leaves
# a civilian factory also slows construction down.
MDAE_try_staff:
    # newer versions of Millennium Dawn no longer have this button
    if hasvar(civilian_factory_employment_var) & industrial_complex_total > 0 & !hasvar(treasury_rate_with_interest):
        # thousands of people behind one step of 5%
        t.w_step := industrial_complex_total*workers_per_civ_fac_display*0.05
        t.w_civ := gdp_total*civil_fac_percent/max(industrial_complex_total*workers_per_civ_fac_display*civilian_factories_manpower_fulfillment, 1)
        t.w_civ := max(t.w_civ, (mod.civilian_factories_productivity*20 + 17.5)*t.pr/workers_per_civ_fac_display)
        t.w_left := t.w_step
        t.w_gain := 0
'''+''.join(f'''        if t.w_left > 0 & {ful} < 0.995 & {tot} > 0:
            t.w_x := min((1 - {ful})*{tot}*{need}, t.w_left)
            t.w_left -= t.w_x
            t.w_gain += t.w_x*({v})*t.pr/{need}
''' for ful,tot,need,v in [('offices_manpower_fulfillment','office_park_total','workers_per_office_display','mod.offices_productivity*50 + 50'),
('agriculture_district_manpower_fulfillment','agriculture_district_total','workers_per_agriculture_district_display','mod.agricolture_productivity_modifier*25 + 25'),
('microchip_plant_manpower_fulfillment','microchip_plant_total','workers_per_microchip_plant_display','mod.microchip_plant_productivity_modifier*35 + 32'),
('composite_plant_manpower_fulfillment','composite_plant_total','workers_per_composite_plant_display','mod.composite_plant_productivity_modifier*30 + 28'),
('synthetic_refinery_manpower_fulfillment','synthetic_refinery_total','workers_per_synthetic_refinery_display','mod.synthetic_refinery_productivity_modifier*10 + 10'),
('internet_stations_manpower_fulfillment','internet_station_total','12','3.5'),
('rail_terminal_manpower_fulfillment','rail_terminal_total','15','2.5')])+'''        if t.w_left > 0 & healthcare_manpower_fulfillment < 0.995:
            t.w_x := (0.15*health_law + 0.05)*population_total*3*(1 - healthcare_manpower_fulfillment)
            t.w_x := min(t.w_x, t.w_left)
            t.w_left -= t.w_x
            t.w_gain += t.w_x*gdp_per_capita*0.0024*t.pr
        if civilian_factory_employment_var > 0.01 & !flag(MDAE_up_staff):
            t.w_x := (t.w_gain - t.w_step*t.w_civ)*100/t.gdp
#LOSS            if t.w_x > 0:
                MDAE_zero!
                t.id := 138
                t.cost := 20
                t.gv := t.w_x*t.one
#LOSS2                MDAE_judge!
        if civilian_factory_employment_var < 0.99 & !flag(MDAE_dn_staff):
            t.w_x := total_unemployed*1000 - v.open_work#SOON - workforce_total_display*15
            if t.w_x > t.w_step:
                MDAE_zero!
                t.id := 139
                t.cost := 20
                t.gv := t.w_step*t.w_civ*100/t.gdp*t.one
#GAIN                MDAE_judge!
'''
STAFF=STAFF.replace('#LOSS2','                t.gv -= t.w_loss\n' if P['stafp'] else '').replace('#GAIN','                t.gv += t.w_loss\n' if P['stafp'] else '').replace('#LOSS','' if not P['stafp'] else '''            # with fewer workers everything is built more slowly: growth that is lost every year
''')
BUY_STAFF=f'''    elif v.goal == 138:
        add_political_power = mdt_pay
        civilian_factory_employment_var -= 0.05
        civilian_factory_employment_var := max(civilian_factory_employment_var, 0)
        {W('MDAE_dn_staff',200)}
        t.done := 1
        {LOG("moved workers out of the civilian factories, [?civilian_factory_employment_var|%0] left")}
    elif v.goal == 139:
        add_political_power = mdt_pay
        civilian_factory_employment_var += 0.05
        civilian_factory_employment_var := min(civilian_factory_employment_var, 1)
        {W('MDAE_up_staff',200)}
        t.done := 1
        {LOG("moved workers into the civilian factories, [?civilian_factory_employment_var|%0] now")}
'''
# the buttons of the sectors further down: jobs they have closed are not open
_BT={'off':'office_employment_var','agr':'agriculture_district_employment_var','chp':'microchip_plant_employment_var','cmp':'composite_plant_employment_var','ref':'synthetic_refinery_employment_var'}
_CH=[('off','offices_manpower_fulfillment','office_park_total','workers_per_office_display','(mod.offices_productivity*50 + 50)*t.pr'),
('agr','agriculture_district_manpower_fulfillment','agriculture_district_total','workers_per_agriculture_district_display','(mod.agricolture_productivity_modifier*25 + 25)*t.pr'),
('chp','microchip_plant_manpower_fulfillment','microchip_plant_total','workers_per_microchip_plant_display','(mod.microchip_plant_productivity_modifier*35 + 32)*t.pr'),
('cmp','composite_plant_manpower_fulfillment','composite_plant_total','workers_per_composite_plant_display','(mod.composite_plant_productivity_modifier*30 + 28)*t.pr'),
('ref','synthetic_refinery_manpower_fulfillment','synthetic_refinery_total','workers_per_synthetic_refinery_display','(mod.synthetic_refinery_productivity_modifier*10 + 10)*t.pr'),
('net','internet_stations_manpower_fulfillment','internet_station_total','t.n_net','t.pr*3.5'),
('ral','rail_terminal_manpower_fulfillment','rail_terminal_total','t.n_ral','t.pr*2.5')]
def _chain(after):
    """GDP (billions) that t.w_left thousand people bring further down the line"""
    L=[x for x in _CH if [y[0] for y in _CH].index(x[0])>=after]
    return ''.join(f"""            if t.w_left > 0 & {ful} < 0.995 & {tot} > 0:
                t.w_x := clamp(({_BT.get(c,'1')} - {ful})*{tot}*{need}, 0, t.w_left)
                t.w_left -= t.w_x
                t.w_gain += t.w_x*t.q_{c}
""" for c,ful,tot,need,v in L)+"""            if t.w_left > 0 & healthcare_manpower_fulfillment < 0.995:
                t.w_x := min(t.n_hea*(1 - healthcare_manpower_fulfillment), t.w_left)
                t.w_left -= t.w_x
                t.w_gain += t.w_x*t.q_hea
"""
def _wait(emp,ful):
    """a week until the next step, so that the workers can arrive first. Not while nobody has left yet"""
    if not P['wpack']:return f"        {W('MDAE_staff_wait',6)}\n"
    return f"""        if {ful} > {emp}:
            {W('MDAE_staff_wait',6)}
"""
def _pack(c,emp,ful):
    """a factory with 7 of 100 places taken lets nobody go before the nineteenth click: then all clicks together count, for everybody who works there"""
    if not P['wpack']:return ''
    return f"""            if t.w_go < 0.001 & {ful} > 0.001:
                t.w_go := min({ful}, 0.1)
                t.w_n := ({emp} - {ful} + t.w_go)*20
"""
_SL=[('civ','civilian_factory_employment_var','civilian_factories_manpower_fulfillment','industrial_complex_total','workers_per_civ_fac_display','MDAE_dn_staff','MDAE_up_staff',138,139,0),
('off','office_employment_var','offices_manpower_fulfillment','office_park_total','workers_per_office_display','MDAE_dn_off','MDAE_up_off',134,135,1),
('agr','agriculture_district_employment_var','agriculture_district_manpower_fulfillment','agriculture_district_total','workers_per_agriculture_district_display','MDAE_dn_agr','MDAE_up_agr',136,137,2)]
if P['labor']:
    STAFF="""
# Millennium Dawn hands workers out in a fixed order: civilian factories first, then offices, farms, chip plants, composites ... and health last.
# When people run out, the last ones in the line stand empty although they bring far more GDP per person. Each button moves five percent.
MDAE_try_staff:
    # newer versions of Millennium Dawn no longer have these buttons
    if hasvar(civilian_factory_employment_var) & !hasvar(treasury_rate_with_interest) & !flag(MDAE_staff_wait):
        # what a thousand people bring in each place
        t.q_civ := (mod.civilian_factories_productivity*20 + 17.5)*t.pr/max(workers_per_civ_fac_display, 1)
"""+''.join(f"""        t.q_{c} := {v}/max({need}, 1)
""" for c,ful,tot,need,v in _CH if c not in('net','ral'))+"""        t.x := max(mod.buildings_worker_requirement_modifier + mod.infrastructure_workforce_requirement_modifier + 1, 0.1)
        t.n_net := t.x*12
        t.n_ral := t.x*15
        t.q_net := t.pr*3.5/t.n_net
        t.q_ral := t.pr*2.5/t.n_ral
"""+("""        # what the workers of the own civilian factories build in a year when everyone is there. Millennium Dawn multiplies the
        # building speed by the share of workers, so the speed of an empty factory says nothing about what its workers would bring
        t.w_bld := max(mod.production_speed_buildings_factor + 1 - construction_speed_output_var, 0)*t.pr
        t.w_bld := t.w_bld*§pw§*v.worth_now/t.gdp*t.civs
        t.w_bld := t.w_bld*industrial_complex_total*§stafp§/max(num_of_civilian_factories, 1)
""" if P['stafp'] and P['wfull'] else """        # what all workers of the own civilian factories build in a year (factories from abroad bring their own)
        t.w_bld := industrial_complex_total*civilian_factories_manpower_fulfillment + num_of_civilian_factories - industrial_complex_total
        t.w_bld := t.bg*industrial_complex_total*§stafp§/max(t.w_bld, 1)
""" if P['stafp'] else '')+"""        # people the hospitals ask for, and what they bring
        t.n_hea := 0
        t.q_hea := 0
        if workers_in_healthcare > 0:
            t.n_hea := workers_in_healthcare*1000/max(healthcare_manpower_fulfillment, 0.1)
            t.q_hea := gdp_per_capita*0.0024*t.pr
        else:
            t.n_hea := (0.15*health_law + 0.05)*population_total*3
            t.q_hea := gdp_per_capita*0.0024*t.pr
"""+''.join(f"""        if {emp} > 0.01 & {tot} > 0 & !flag({up}):
            # people who really leave: a group that is short of people itself lets fewer go
            t.w_go := clamp({ful} - {emp} + 0.05, 0, 0.05)
            t.w_n := 1
{_pack(c,emp,ful)}            t.w_left := t.w_go*{tot}*{need}
            t.w_loss := t.w_left*t.q_{c}
            t.w_gain := 0
"""+_chain(k)+f"""            t.w_x := (t.w_gain - t.w_loss)*100/t.gdp*t.one
{"            t.w_x -= t.w_go*t.w_bld"+chr(10) if c=="civ" and P["stafp"] else ""}{"            t.w_x := t.w_x/t.w_n"+chr(10) if P["wpack"] else ""}            if t.w_x > 0:
                MDAE_zero!
                t.id := {i}
                t.cost := 20
                t.gv := t.w_x
                MDAE_judge!
        if {emp} < 0.99 & {tot} > 0 & !flag({dn}):
            t.w_step := {tot}*{need}*0.05
            t.w_x := total_unemployed*1000 - v.open_work#SOON - workforce_total_display*15
            if t.w_x > t.w_step:
                MDAE_zero!
                t.id := {j}
                t.cost := 20
                t.gv := t.w_step*t.q_{c}*100/t.gdp*t.one
{"                t.gv += t.w_bld*0.05"+chr(10) if c=="civ" and P["stafp"] else ""}                MDAE_judge!
""" for c,emp,ful,tot,need,dn,up,i,j,k in _SL)
    BUY_STAFF=''.join(f"""    elif v.goal == {i}:
        add_political_power = mdt_pay
        {emp} -= 0.05
        {emp} := max({emp}, 0)
        {W(dn,200)}
{_wait(emp,ful)}        t.done := 1
        {LOG(f"moved workers out of the {n}, [?{emp}|%0] left")}
    elif v.goal == {j}:
        add_political_power = mdt_pay
        {emp} += 0.05
        {emp} := min({emp}, 1)
        {W(up,200)}
        {W('MDAE_staff_wait',6)}
        t.done := 1
        {LOG(f"moved workers into the {n}, [?{emp}|%0] now")}
""" for (c,emp,ful,tot,need,dn,up,i,j,k),n in zip(_SL,('civilian factories','offices','agriculture districts')))
# empty civilian factories never finish an order, so only as far as they have workers are people kept for the buildings that are ordered
STAFF=STAFF.replace('#SOON','*t.w_soon' if P['wback'] else '')
if P['wback']:
    _a="    if hasvar(civilian_factory_employment_var) & !hasvar(treasury_rate_with_interest) & !flag(MDAE_staff_wait):\n" if P['labor'] else "    if hasvar(civilian_factory_employment_var) & industrial_complex_total > 0 & !hasvar(treasury_rate_with_interest):\n"
    assert STAFF.count(_a)==1
    STAFF=STAFF.replace(_a,_a+'''        # how much of the building speed is there: factories from abroad bring their own workers
        t.w_soon := industrial_complex_total*civilian_factories_manpower_fulfillment + num_of_civilian_factories - industrial_complex_total
        t.w_soon := clamp(t.w_soon/max(num_of_civilian_factories, 1), 0, 1)
''')
if P['stafp'] and not P['labor']:
    _a='        t.w_left := t.w_step\n        t.w_gain := 0\n';assert STAFF.count(_a)==1
    STAFF=STAFF.replace(_a,_a+'''        # five percent of their workers are five percent of the building speed (factories from abroad bring their own)
        t.w_loss := industrial_complex_total*civilian_factories_manpower_fulfillment + num_of_civilian_factories - industrial_complex_total
        t.w_loss := t.bg*industrial_complex_total*0.05*§stafp§/max(t.w_loss, 1)
''')
    STAFF=STAFF.replace('            if t.w_x > 0:\n','            t.w_y := t.w_x*t.one\n            if t.w_y > t.w_loss:\n')

# Japan starts in a lost decade: a national spirit makes every step of the economic cycle up to ten times as expensive.
# Its own decisions wear that spirit down. National focuses unlock them, the mod then uses them.
# number, decision, focus that unlocks it, price, days, days to wait, points of recovery, name in the log
SLUMPS=[(141,'JAP_cash_transfers_households_decision','JAP_cash_transfers_households',75,180,0,4,'paid households directly'),
(142,'JAP_temporary_consumption_tax_cut','JAP_temporary_tax_cuts',100,365,0,8,'cut the consumption tax for a year'),
(143,'JAP_active_public_investment_decision','JAP_active_public_investment',75,120,0,4,'started public investment'),
(144,'JAP_stimulating_demand_durable_goods_decision','JAP_stimulating_demand_durable_goods',75,180,0,5,'supported the demand for durable goods'),
(145,'JAP_wage_negotiations','JAP_expectation_of_being_rewarded',75,180,2,4,'started wage negotiations')]
TRY_SLUMP='''
MDAE_try_slump:
    if any(idea(JAP_entrenched_demand_shortfall_idea_1) | idea(JAP_entrenched_demand_shortfall_idea_2) | idea(JAP_entrenched_demand_shortfall_idea_3)) & !mission(bankruptcy_incoming_collapse):
        # what one point is worth: the whole way out is 65 points and opens three steps of the cycle
        t.slump := t.bg/t.speed*0.35 + t.pg*3 + t.unrest*7 + 1
        t.slump *= 0.0154
        if any(idea(JAP_entrenched_demand_shortfall_idea_1) & JAP_demand_recovery_progress > 29 | idea(JAP_entrenched_demand_shortfall_idea_2) & JAP_demand_recovery_progress > 59 | idea(JAP_entrenched_demand_shortfall_idea_3) & JAP_demand_recovery_progress > 84) & !flag(MDAE_f_146):
            MDAE_zero!
            t.id := 146
            t.cost := 25
            t.gv := t.slump*20
            MDAE_judge!
'''+''.join(f'''        if focus({fo}) & JAP_demand_recovery_progress < 85 & !flag(MDAE_f_{i}) & !decision({n}):
            MDAE_zero!
            t.id := {i}
            t.cost := {c}
            t.gv := t.slump*{p}
            {"t.lump := 8" if i==144 else "t.gv -= t.f_ptax*0.1/t.h" if i==142 else "t.gv -= t.f_soc*0.05/t.h" if i==141 else ""}
            MDAE_judge!
''' for i,n,fo,c,d,w,p,_ in SLUMPS).replace('            \n','')
# Millennium Dawn 2.1 has no such buttons any more: every kind of building gets a priority from 1 to 10 instead, and changing it is free.
# (name, people it asks for, people it has)
_SEC=[('civilian_factory','civ_facs'),('office','offices'),('agriculture_district','agriculture_district'),('healthcare','healthcare'),('synthetic_refinery','synthetic_refinery'),
('military_factory','mil_facs'),('naval_factory','dockyards'),('internet_station','internet_stations'),('rail_terminal','rail_terminals'),('microchip_plant','microchip_plant'),
('composite_plant','composite_plant'),('nuclear_reactor','nuclear_reactors'),('fossil_powerplant','fossil_powerplants'),('renewable_energy','renewable_energy'),('bureaucracy','bureaucracy')]
def _worth(n,w):
    if n in('nuclear_reactor','fossil_powerplant','renewable_energy'):return '    t.x := 1000000\n'   # without power nothing works
    if n in('military_factory','naval_factory'):return '    t.x := 900000\n'   # few people, and in 2.0.3 they are served first as well
    if n=='bureaucracy':return '    t.x := 0\n'
    x=f'    t.x := {n}_gdp_max/max(max_workers_in_{w}, 0.00001)\n'
    if n=='civilian_factory' and P['stafp']:
        # what a civilian factory builds counts too (worked out while choosing buildings)
        x=f'    t.x := {n}_gdp_max/max(max_workers_in_{w}, 0.00001)\n    if !flag(MDAE_no_build):\n        t.x += t.w_build\n'
    return x
PRIO="""
# Workers go to buildings by priority. When there are not enough of them, the kinds that bring the most per worker come first
MDAE_priorities:
    t.sum := """+' + '.join(f'{n}_priority*{i+1}' for i,(n,w) in enumerate(_SEC))+"""
    # changed by hand: the player decides for the next half year
    if v.prio_sum > 0 & v.prio_sum != t.sum:
        v.prio_sum := 0
        """+W('MDAE_prio_wait',180)+"""
    t.pool := total_unemployed + """+' + '.join(f'workers_in_{w}' for n,w in _SEC)+"""
    t.all := """+' + '.join(f'max_workers_in_{w}' for n,w in _SEC)+"""
    if t.all > t.pool & !flag(MDAE_prio_wait):
        clear_temp_array = mdt_ar
        clear_temp_array = mdt_aj
        clear_temp_array = mdt_ap
"""+''.join(''.join('    '+l+'\n' for l in _worth(n,w).rstrip('\n').split('\n'))+f"""        add_to_temp_array = {{ mdt_ar = mdt_x }}
        t.x := max_workers_in_{w}
        add_to_temp_array = {{ mdt_aj = mdt_x }}
        add_to_temp_array = {{ mdt_ap = 1 }}
""" for n,w in _SEC)+"""        t.n := 0
        t.cut := 0
        while t.n < 15:
            t.n += 1
            find_highest_in_array = { array = mdt_ar value = mdt_top index = mdt_i }
            t.job := t.aj[t.i]
            t.ar[t.i] := -1
            t.all -= t.job
            if t.cut == 0:
                if t.pool >= t.job:
                    t.pool -= t.job
                    t.ap[t.i] := 10
                else:
                    # the first kind that does not get everybody: as much priority as the ones before it can spare
                    t.cut := 1
                    t.x := (t.pool*10 - t.all)/max(t.job, 0.00001)
                    t.ap[t.i] := clamp(round(t.x - 0.5), 1, 10)
        t.new := """+' + '.join(f't.ap[{i}]*{i+1}' for i in range(len(_SEC)))+"""
        if t.new != t.sum:
"""+''.join(f"""            {n}_priority := t.ap[{i}]
""" for i,(n,w) in enumerate(_SEC))+"""            ingame_update_setup!
        v.prio_sum := t.new
"""
BUY_SLUMP=f'''    elif v.goal == 146:
        t.before := political_power - 1
        activate_decision = JAP_overcome_the_slump
        if political_power > t.before:
            add_political_power = mdt_pay
        {W('MDAE_f_146',30)}
        t.done := 1
        {LOG("moved the recovery of demand onward")}
'''+''.join(f'''    elif v.goal == {i}:
        t.before := political_power - 1
        activate_decision = {n}
        if political_power > t.before:
            add_political_power = mdt_pay
        {W(f'MDAE_f_{i}',d+w+1)}
        t.done := 1
        {LOG(l)}
''' for i,n,fo,c,d,w,p,l in SLUMPS)
if not P['slump']:TRY_SLUMP=BUY_SLUMP=''
# hook both into the list of moves
a='''    else:
        # it was refused: leave it alone for half a year'''
assert BUY.count('    ingame_update_setup!\n    if t.done == 1:\n        v.last_action := v.goal')==1
BUY=BUY.replace('    ingame_update_setup!\n    if t.done == 1:\n        v.last_action := v.goal',(BUY_FAC if P['fac'] else '')+(BUY_STAFF if P['staff'] else '')+BUY_SLUMP+'    ingame_update_setup!\n    if t.done == 1:\n        v.last_action := v.goal')
a='''        v.goal_cost := t.best_cost
        if v.goal == 0:'''
assert POLICY.count(a)==1
POLICY=POLICY.replace(a,('''        if !flag(MDAE_no_laws):
            MDAE_try_factions!
''' if P['fac'] else '')+('''        MDAE_try_staff!
''' if P['staff'] else '')+('        if !flag(MDAE_no_laws):\n            MDAE_try_slump!\n' if P['slump'] else '')+('' if not P['odr'] or not P['endn'] else '        MDAE_try_end!\n')+(a if not P['odr'] or not P['endn'] else a.replace('t.best_cost','t.best_cost + t.endh')))
import re as _re
_g=_re.findall(r'(?:if|elif) v\.goal == (\d+):',BUY)
assert len(_g)==len(set(_g)),('two moves share a number',sorted(x for x in set(_g) if _g.count(x)>1))
FPARTS=([TRY_FAC,START_FAC] if P['fac'] else [])+([STAFF] if P['staff'] else [])+([PRIO] if P['labor'] else [])+([TRY_SLUMP] if P['slump'] else [])
if __name__=='__main__':
    for i,n,_,_ in DEC:print(i,n,{k:v for k,v in D[n].items()})
