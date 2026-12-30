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
132:('Party propaganda','Propaganda do partido'),133:('Religious schools','Escolas religiosas'),138:('Fewer workers in civilian factories','Menos trabalhadores nas fábricas civis'),146:('The next step out of the lost decade','O próximo passo para sair da década perdida'),141:('Direct household support','Apoio direto às famílias'),142:('A temporary consumption tax cut','Um corte temporário do imposto sobre consumo'),143:('Public investment','Investimento público'),144:('Support for durable goods','Apoio aos bens duráveis'),145:('Wage negotiations','Negociações salariais'),139:('More workers in civilian factories','Mais trabalhadores nas fábricas civis')}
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
    if !mission(bankruptcy_incoming_collapse):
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
# A civilian factory builds just as fast without workers, so when people run out, the last ones in the line bring more GDP per person.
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
            if t.w_x > 0:
                MDAE_zero!
                t.id := 138
                t.cost := 20
                t.gv := t.w_x*t.one
                MDAE_judge!
        if civilian_factory_employment_var < 0.99 & !flag(MDAE_dn_staff):
            t.w_x := total_unemployed*1000 - v.open_work - workforce_total_display*15
            if t.w_x > t.w_step:
                MDAE_zero!
                t.id := 139
                t.cost := 20
                t.gv := t.w_step*t.w_civ*100/t.gdp*t.one
                MDAE_judge!
'''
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
''' if P['staff'] else '')+('        if !flag(MDAE_no_laws):\n            MDAE_try_slump!\n' if P['slump'] else '')+a)
import re as _re
_g=_re.findall(r'(?:if|elif) v\.goal == (\d+):',BUY)
assert len(_g)==len(set(_g)),('two moves share a number',sorted(x for x in set(_g) if _g.count(x)>1))
FPARTS=([TRY_FAC,START_FAC] if P['fac'] else [])+([STAFF] if P['staff'] else [])+([TRY_SLUMP] if P['slump'] else [])
if __name__=='__main__':
    for i,n,_,_ in DEC:print(i,n,{k:v for k,v in D[n].items()})
