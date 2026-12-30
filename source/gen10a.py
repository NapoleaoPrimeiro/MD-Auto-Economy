"""Source of the effects of the new version (part A: money, laws, taxes). Uses the small language in dsl.py"""
from dsl import *
# code, level variable, category number in Millennium Dawn, price-list effect, cost array, price modifier, levels, name
LAWS=[('bur','bureau_law',0,'automation_select_bureaucracy','array_bureaucracy_spend','bureaucracy_cost_factor',5),
('pol','police_law',1,'automation_select_crime_fighting','array_security_spend','crime_fighting_cost_factor',5),
('edu','education_law',2,'automation_select_education_budget','array_education_spend','education_budget_cost_factor',5),
('hea','health_law',3,'automation_select_health_budget','array_health_spend','health_budget_cost_factor',6),
('soc','social_law',4,'automation_select_social_budget','array_social_spend','social_budget_cost_factor',6),
('mil','military_law',5,'automation_select_military_spending','array_defence_spend','military_spending_cost_factor',10)]
EXPECT=['expected_adm_spending','expected_police_spending','expected_edu_spending','expected_health_spending','expected_welfare_spending','expected_military_sp']
def ids(k,up):return 10*(k+1)+(1 if up else 2)
def chain(var,vals,out,ind='    '):
    """if/elif list: out := value for var == key"""
    s='';k0=True
    for k,x in vals:
        s+=f'{ind}{"if" if k0 else "elif"} {var} == {k}:\n{ind}    {out} := {x}\n';k0=False
    return s
READ='''
# Buyers pay for your exports with factories that build for you. The game only tells how many factories are free in the end,
# so this works back how many of them came from trade.
MDAE_count_traded:
    v.traded := 0
    t.cg := clamp(corporate_tax_rate*max(mod.consumer_goods_factor + 1, 0)*0.015, 0, 0.9)
    t.oilciv := (resource_imported@oil + resource_imported@tungsten + resource_imported@chromium)/8
    t.x := max((num_of_civilian_factories + num_of_military_factories)*t.cg - 0.5, 0)
    t.x := (num_of_available_civilian_factories - num_of_civilian_factories + t.oilciv + t.x)/(1 - t.cg)
    v.traded := round(t.x)*§trade§

# Works out what money, Political Power, stability and factories are worth right now.
# Everything is measured in "% of GDP per year", so very different moves can be compared.
MDAE_read:
    t.gdp := max(gdp_total, 0.05)
    # weekly billions -> % of GDP per year
    t.k := 5200/t.gdp
    t.bal := treasury_rate*t.k
    # during a cheap IMF loan no interest is paid, but the budget has to be balanced as if it was
    if any(mission(cheap_loan_from_the_imf_mission) | flag(paused_debt_repayment)):
        t.bal -= debt_rate*t.k
    t.years := MDAE_end_year - g.year - g.month*0.08
    t.h := clamp(t.years, 3, 12)
    # what a one-off gain is worth per year
    t.one := max(1/t.h, 0.15)
    v.reserve := max(display_expense*2, 0.02)
    # what can be spent per year for good: the balance, printed money and spare cash spread over some years
    t.cash := (treasury - v.reserve)/t.gdp*100
    t.x := clamp(t.years, 2, 5)
    t.soft := clamp(t.cash, 0, 150)/t.x + t.bal + v.print_inc*t.k*§print_w§
    t.risk := clamp((interest_rate - 5)*§lrisk§ + 1, 1, 3)
    t.lowmoney := 0
    if t.soft < -0.5:
        t.lowmoney := 1
    # all spending that inflation makes dearer, without that surcharge
    t.infb := (bureaucracy_gain + security_gain + education_gain + health_gain + welfare_gain + infra_gain + border_control_gain + united_nations_expenses + additional_expenses_rate)/max(mod.inflation_cost_multiplier_modifier + 1, 0.2)
    # productivity: 1 point of its growth modifier in % of GDP per year
    t.prod := max(overall_productivity, 50)
    t.centre := max(1000, g.productivity_center)
    t.pr := t.prod/t.centre
    t.cpg := max(mod.country_productivity_growth_modifier + 1, 0.05)
    t.pg := clamp((g.average_world_productivity/t.prod - 1)*0.5 + 1, 0, 2)*600*t.cpg/t.prod
    t.grow := max(mod.productivity_growth_modifier*t.pg, 0)
    # factories: how many really work for you, and what one of them adds per year
    t.speed := max(mod.production_speed_buildings_factor + 1, 0.2)
    # a factory leased or given back in this same run may only show up in the game's own count the next day
    t.ncf := num_of_civilian_factories
    if t.moved != 0:
        t.ncf := t.ncf0 + t.moved
    t.fac := t.ncf + num_of_military_factories + v.traded
    t.cgf := max(mod.consumer_goods_factor + 1, 0)*0.015
    t.cg := clamp(corporate_tax_rate*t.cgf, 0, 0.95)
    t.oilciv := (resource_imported@oil + resource_imported@tungsten + resource_imported@chromium)/8
    # the game takes whole factories and rounds down (developer diary of 2023); Millennium Dawn has no minimum
    t.goods := max(round(t.fac*t.cg - 0.499), 0)
    t.civs := max(t.ncf + v.traded - t.goods - t.oilciv, 0)
    # Millennium Dawn: every factory makes 4 points of construction a day
    t.cw := t.speed*§pw§*v.worth_now/t.gdp
    t.bg := t.cw*t.civs
    # what 1% of GDP of extra money per year is worth: it can pay for a lower corporate tax, which frees factories
    t.cgain := t.fac*t.cgf*t.cw + t.pg*0.002
    t.cdown := t.cgain
    t.cavg := t.cgain
    # few factories: consumer goods only take whole ones, so most points cost nothing and a few cost a whole factory
    # while it saves for the next factory, that one is counted too: a tax that eats it up at once makes no sense
    t.saving := 0
    if t.civs < §save§ & leased_factories < 20 & rented_civilian_factories < 1 & t.years > 2.5 & !flag(MDAE_no_tricks) & !flag(MDAE_dry):
        t.saving := 1
    t.factor := t.fac + t.saving
    t.goodsx := max(round(t.factor*t.cg - 0.499), 0)
    if t.fac < §tfew§:
        t.point := max(t.factor*t.cgf, 0.001)
        t.over := t.factor*t.cg - t.goodsx
        t.cgain := t.pg*0.002
        t.cdown := t.cgain
        t.nextup := t.over + t.point
        if t.nextup >= 1:
            t.cgain += t.cw
        if t.goodsx >= 1:
            t.togo := t.over/t.point + 1
            t.cdown += t.cw/t.togo
    t.lam0 := §lam0§
    t.lamavg := §lam0§
    t.sink := 0
    if corporate_tax_rate > 0 & !flag(no_corporate_tax_rate_change):
        t.a := t.cdown - v.pp_worth*0.001*tax_rate_change
        t.a := t.a/max(v.ctax_share, 0.1)*§lamk§
        t.lam0 := clamp(t.a, §lam0§, 1.5)
        t.a := t.cavg - v.pp_worth*0.001*tax_rate_change
        t.a := t.a/max(v.ctax_share, 0.1)*§lamk§
        t.lamavg := clamp(t.a, §lam0§, 1.5)
        t.sink := 1
    # with few factories the best use of money is leasing the next one: until that can be paid, money is worth what it would bring
    t.lsave := -999
    t.llam := 0
    if t.saving == 1:
        t.x := (mod.inflation_cost_multiplier_modifier + 1)*0.1 + gdp_per_capita*0.001
        t.lsave := (leased_factories + 1)*t.x*t.k
        t.llam := clamp((1 - t.cg)*t.cw/t.lsave, 0, 1.5)
    # one more Political Power per day for a year, and one more % of stability
    t.ppd := v.pp_worth*0.547
    t.sig := political_power_daily*t.ppd*0.006
    if stability < 0.5:
        t.sig += t.grow*0.005/t.cpg + 0.01*§sig§
    if stability < 0.4:
        t.sig += 0.03*§sig§
    if stability < 0.3:
        t.sig += 0.07*§sig§
    if stability < 0.2:
        t.sig += 0.12*§sig§
    if stability > 0.96:
        t.sig := 0
    # protests: how far the laws are below what people expect
    t.gap := (expected_adm_spending + expected_police_spending + expected_edu_spending + expected_health_spending + expected_welfare_spending + expected_military_sp) - (bureau_law + police_law + education_law + health_law + social_law + military_law)
    # Millennium Dawn's monthly protest growth, and where the strength will be in ten months
    t.drift := t.gap*0.5 - 1
    if idea(recession):
        t.drift += 3
    elif idea(depression):
        t.drift += 4
    if interest_rate > 8.9:
        t.drift += interest_rate*0.5 - 4.45
    if cb_policy_rate > 8.9:
        t.drift += cb_policy_rate*0.5 - 4.45
    t.danger := t.drift*10 + protest_strength
    if flag(MD_protest_cooldown):
        t.danger -= 25
    # a protest movement only turns into a revolt when one of Millennium Dawn's reasons for it stays unsolved
    t.badcor := 0
    if any(idea(corruption_level_10) | idea(corruption_level_09) | idea(corruption_level_08) | idea(corruption_level_07) | idea(corruption_level_06) | idea(corruption_level_05)):
        t.badcor := 1
    t.cause := 0
    if any(t.badcor == 1 | government_coalition_strength < 0.3 | interest_rate > 7.5 | idea(stagnation) | idea(recession) | idea(depression)) & no(MD_has_fixed_econ):
        t.cause := 1
    if any(t.badcor == 1 | government_coalition_strength < 0.3 | {has_elections = no} | months_at_war > 30) & no(MD_has_fixed_political):
        t.cause := 1
    if any(t.cause == 0 | flag(disabled_protests_system)):
        t.danger := min(t.danger, 20)
    # a revolt is running: it only ends well when the strength reaches zero before its time is up
    if mission(MD_incoming_revolt):
        t.need := protest_strength/max(v.revolt_left, 2)
        t.danger := (t.drift + t.need)*10 + 45
        if protest_strength < 1:
            t.danger := t.drift*10 + 25
    # what one law level more is worth for calm; it changes the strength by about 5 in that time
    t.unrest := clamp(t.danger*0.06 - 0.9, 0, 5)*§unrest§
    # when a revolt threatens, calm goes before a balanced budget; in a deep deficit cutting stays possible
    t.floor := 0
    if t.danger > 50:
        t.floor := -4
    t.maycut := 1
    if t.danger > 45 & t.soft > -4:
        t.maycut := 0

MDAE_zero:
    t.dm := 0
    t.gv := 0
    t.ds := 0
    t.dp := 0
    t.lump := 0

# What 1% of GDP of extra money per year is worth when the balance is mdt_x: a lot in a deficit, little in a surplus
MDAE_money_worth:
    if t.x > 0:
        t.lam := t.lam0/(t.x*§lams§ + 1)
        if t.x > 2 & t.sink == 0:
            t.lam := 0.02
    else:
        # a small deficit is harmless while the debt is small: the economy grows faster than the debt
        t.tol := clamp((§ltop§ - v.debt_pct)*0.02, 0, 1)*§ltol§
        t.lam := clamp((t.x + t.tol)*-§lslope§ + t.lam0, t.lam0, 2.5)
    if t.x < t.lsave & t.lam < t.llam:
        t.lam := t.llam
    t.lam *= t.risk

# Gives one possible move a score per Political Power and remembers the best one.
# dm = weekly money, lump = one-off price, gv = growth, ds = stability, dp = Political Power per day
MDAE_judge:
    t.x := t.dm*t.k*0.5 + t.soft
    MDAE_money_worth!
    # with a comfortable surplus nobody needs higher taxes, budget cuts or printed money
    if t.soft > §rich§ & t.soft > t.lsave & t.dm >= 0 & t.lump <= 0:
        t.lam := 0
    t.dmp := t.dm*t.k
    t.val := t.dmp*t.lam + t.gv + t.ds*100*t.sig + t.dp*t.ppd - t.lump/t.gdp*15*t.lam
    t.score := t.val*1000/max(t.cost, 8)
    t.fit := 1
    # some countries pay ten times the price until a national focus is done; more than 2500 cannot be saved at all
    t.far := political_power_daily*400 + political_power
    if any(t.cost > 2000 | t.cost > t.far):
        t.fit := 0
    # a move that costs money every week must be affordable
    t.after := t.soft + t.dmp
    if t.dm < 0 & t.after < t.floor:
        t.fit := 0
        # except cheap ways to earn more Political Power in a deep crisis, because everything that ends it costs that
        if t.soft < §burx§ & t.dp > 0.2 & t.cost < 60:
            t.fit := 1
    if any(t.id == v.ban1 | t.id == v.ban2):
        t.fit := 0
    if t.fit == 1 & t.score > t.best:
        t.best := t.score
        v.goal := t.id
        t.best_cost := t.cost
        v.goal_lump := t.lump
        t.best_val := t.val

# Price of a budget law from Millennium Dawn's own list, which also knows every country's blocks
MDAE_ask_law:
    clear_temp_array = automation_budget_laws
    clear_temp_array = automation_budget_costs
    t.ok := 0
    MDAE_zero!
'''+chain('automation_budget_category',[(k,None) for k in []],'x')
READ+=''.join(f'    {"if" if k==0 else "elif"} automation_budget_category == {k}:\n        {l[3]}!\n' for k,l in enumerate(LAWS))
READ+='''    if automation_budget_next_level > 0 & automation_budget_next_level <= automation_budget_laws[num]:
        t.ok := 1
        t.i := automation_budget_current_level - 1
        t.j := automation_budget_next_level - 1
        t.price := automation_budget_costs[t.j]
'''
def lawcand(k,up):
    c,var,cat,sel,arr,cf,n=LAWS[k];d=1 if up else -1;i=ids(k,up)
    lock=f'any(!flag(MDAE_dn_{c}) | t.unrest > 2)' if up else f'any(!flag(MDAE_up_{c}) | t.soft < -4) & t.maycut == 1'
    lim=f'{var} < {n} & !mission(bankruptcy_incoming_collapse) & !mission(cheap_loan_from_the_imf_mission)' if up else f'{var} > 1'
    extra=''
    if c=='mil':
        # only with money trouble, in peace, never under the second level or far under what people expect
        if up:return ''
        lim='military_law > 2 & military_law > expected_military_sp';extra=' & has_war = no & MDAE_mode != 2 & t.lowmoney == 1'
        extra=' & {has_war = no} & MDAE_mode != 2 & t.lowmoney == 1'
    s=f'''    if {lim} & {lock}{extra}:
        temp automation_budget_category := {cat}
        temp automation_budget_current_level := {var}
        temp automation_budget_next_level := {var} {"+" if up else "-"} 1
        MDAE_ask_law!
        if t.ok == 1:
            t.id := {i}
            t.cost := max(mod.{cf} + 1, 0)*t.price
            t.dm := {arr}[t.i] - {arr}[t.j]
            t.gv := t.unrest*{d}
'''
    if up:s+=f'''            if mission(MD_incoming_protest_movement) & {EXPECT[k]} > {var}:
                t.gv += 1.5
'''
    if c=='hea':
        s+=f'''            t.m1 := max({var}*0.15 - 0.1, 0.1)
            t.m2 := max(automation_budget_next_level*0.15 - 0.1, 0.1)
            t.up := (t.m2/t.m1 - 1)*healthcare_gdp_var*t.pr*100/t.gdp
            t.gv += t.up*t.one
            t.dm += tax_gain*t.up/100
            t.ds := {0.03*d}
            t.dp := {0.05*d}
'''
    if c=='soc':
        s+=f'''            t.ds := {0.03*d}
            t.dp := political_power_daily*{0.04*d} + {0.06*d}
'''
    if c=='pol':
        s+=f'''            t.ds := {0.05*d}
            t.dp := {-0.12*d}
'''
    if c=='bur':
        s+=f'''            t.dp := {0.25*d}
            t.gv += t.bg/t.speed*{-0.05*d}
'''
    if c=='edu':
        a='t.i' if up else 't.j'
        s+=f'''            t.gv += ({a}*0.05 + 0.1)*t.pg*{d} + t.bg/t.speed*{0.012*d} + {0.12*d}
            t.ds := {0.012*d}
            t.dp := {a}*{-0.025*d}
'''
    if c=='mil':
        s+=f'''            t.ds := 0.05
'''
    return s+'            MDAE_judge!\n'
TRY_LAWS='\n# Budget laws, one step up or down\nMDAE_try_laws:\n'+''.join(lawcand(k,u) for k in range(6) for u in(True,False))
TRY_TAX='''
# Taxes, one point up or down. Corporate tax also takes factories away as consumer goods.
MDAE_try_taxes:
    MDAE_zero!
    t.cost := tax_rate_change
    if corporate_tax_rate > 0:
        t.cpt := corporate_tax/corporate_tax_rate
        v.ctax_share := t.cpt*t.k
    t.cpt := v.ctax_share/t.k
    if population_tax_rate > 0:
        t.ppt := population_tax/population_tax_rate
        v.ptax_share := t.ppt*t.k
    t.ppt := v.ptax_share/t.k
    if !flag(no_corporate_tax_rate_change):
        if corporate_tax_rate < 50 & !flag(MDAE_dn_ctax):
            t.id := 71
            t.dm := t.cpt
            t.gv := t.cgain*-1
            MDAE_judge!
        if corporate_tax_rate > 0 & !flag(MDAE_up_ctax):
            t.id := 72
            t.dm := t.cpt*-1
            t.gv := t.cdown
            MDAE_judge!
    MDAE_zero!
    if !flag(no_personal_tax_rate_change):
        if population_tax_rate < 50 & !flag(MDAE_dn_ptax):
            t.id := 73
            t.dm := t.ppt
            t.ds := -0.01
            MDAE_judge!
        if population_tax_rate > 0 & !flag(MDAE_up_ptax):
            t.id := 74
            t.dm := t.ppt*-1
            t.ds := 0.01
            MDAE_judge!
'''
CYC=[('depression',150,.20,.05),('recession',200,.10,.03),('stagnation',250,.05,.02),('stable_growth',300,.10,.02),('fast_growth',350,.10,.02)]
COR=[(10,.05),(9,.05),(8,.05),(7,.05),(6,.05),(5,.05),(4,.02),(3,.02),(2,.01)]
TRADE=['md_closed_economy','consumption_economy','semi_consumption_economy','mixed_economy','export_economy','globalized_trade_economy']
MINING=['full_environmental_protections','partial_environmental_protections','balanced_protections','economic_motivated_mining','strip_mining']
REGS=['comprehensive_regulations','strong_regulations','standard_regulations','light_regulations','minimal_regulations']
def ideachain(names,out,ind='    ',start=1):
    return ''.join(f'{ind}{"if" if k==0 else "elif"} idea({n}):\n{ind}    {out} := {k+start}\n' for k,n in enumerate(names))
BOOM={0:' & !idea(fast_growth)',2:' & any(!idea(fast_growth) | v.debt_pct < 50)'}.get(P['boom'],'')
TRY_BIG='''
# Economic cycle and corruption
MDAE_try_big:
    if yes(MDAE_cycle_can_climb) & !mission(bankruptcy_incoming_collapse) & econ_cycle_upg_cost > 0'''+BOOM+''':
        MDAE_zero!
        t.id := 81
        t.lump := econ_cycle_upg_cost
        t.gv := t.pg*1.5
'''+''.join(f'''        {"if" if k==0 else "elif"} idea({n}):
            t.cost := {pp}
            t.gv += t.bg/t.speed*{sp}{' + 0.4 + t.unrest*5' if k<2 else ' + t.unrest*1.5' if k==2 else ''}
            t.ds := {st}
''' for k,(n,pp,sp,st) in enumerate(CYC))+'''        t.cost *= max(mod.economic_cycles_cost_factor + 1, 0)
        v.cycle_price := t.cost
        # borrow for it only while interest is safe
        t.canpay := 0
        if t.cash > 0:
            t.canpay := t.cash*t.gdp/100
        t.maxint := 9
        if any(idea(depression) | idea(recession)):
            t.maxint := 14
        if any(t.canpay > t.lump | interest_rate < t.maxint):
            MDAE_judge!
    if yes(MDAE_corruption_can_drop):
        MDAE_zero!
        t.id := 82
        t.cost := max(mod.corruption_cost_factor + 1, 0)*300
        t.cor := 0.05
        if any(idea(corruption_level_04) | idea(corruption_level_03)):
            t.cor := 0.02
        elif idea(corruption_level_02):
            t.cor := 0.01
        t.dm := t.cor/max(mod.tax_gain_multiplier_modifier + 1, 0.2)*tax_gain
        t.gv := t.grow*0.02/t.cpg + 0.04
        # level 4 or better takes away one of the reasons for a revolt
        if t.badcor == 1:
            t.gv += t.unrest*1.5
        MDAE_judge!
'''
TRY_UN='''
# Three aid programs of the United Nations take 1 to 2.5% of the income of their members, and give them almost nothing
MDAE_try_un:
'''+''.join(f'''    if idea(un_aid_{k}_member) & united_nations_{f}_funding > 0:
        MDAE_zero!
        t.id := {i}
        t.cost := 100
        t.dm := united_nations_{f}_funding
        t.gv := {g}
        MDAE_judge!
''' for k,f,i,g in(('esco','unescoe',75,'-0.01'),('ido','unido',76,'t.bg/t.speed*-0.025'),('cdf','uncdf',77,'t.grow/t.cpg*-0.025')))
TRY_LAW2='''
# Trade, employment, mining, maintenance and healthcare ownership laws
MDAE_try_other_laws:
    t.lv := 0
'''+ideachain(TRADE,'t.lv')+'''    # more open trade: fewer consumer goods, more export income
    if t.lv > 0 & t.lv < 6 & !flag(trade_increase_blocked) & !flag(MDAE_x_trade):
        t.go := 1
        if fuel_ratio < 0.5 & resource_produced@oil > 4:
            t.go := 0
        if flag(MDAE_oil_home):
            t.go := 0
        if t.go == 1:
            MDAE_zero!
            t.id := 83
            t.cost := max(mod.trade_laws_cost_factor + 1, 0)*150
            t.share := 0.24
            if t.lv < 3:
                t.share := 0.6
            elif t.lv == 3:
                t.share := 0.25
            t.dm := resource_sale_rate*t.share
            t.gv := t.fac*corporate_tax_rate*0.00045*t.cw
            MDAE_judge!
    # the tanks ran dry and nobody sells enough: a step back keeps more of the country's own oil at home
    if t.lv > 2 & flag(MDAE_dry) & resource_produced@oil > 4 & !flag(trade_decrease_blocked) & !flag(MDAE_x_trade):
        t.share := 0.15
        if t.lv == 4:
            t.share := 0.1
        if t.lv == 3:
            t.share := 0.2
        MDAE_zero!
        t.id := 113
        t.cost := max(mod.trade_laws_cost_factor + 1, 0)*150
        # fuel per hour this saves, compared with what the country burns
        t.save := resource_produced@oil*t.share*16
        t.save *= max(mod.fuel_gain_factor + 1, 0.1)
        t.gv := t.save/max(v.fuel_use, 1)*§tdn§
        t.gv -= t.fac*corporate_tax_rate*0.00045*t.cw
        t.dm := resource_sale_rate*-0.24
        MDAE_judge!
    # employment rules: looser when workers run out, stricter when unemployment hurts stability
    t.lv := 3
'''+ideachain(REGS,'t.lv')+'''    t.emp := (workforce_total_display - total_unemployed)/max(workforce_total_display, 0.01)
    if t.lv < 5 & total_unemployed_percentage_display < 0.04 & !flag(MDAE_x_regs):
        MDAE_zero!
        t.id := 84
        t.price := 75
        if t.lv == 4:
            t.price := 100
        elif t.lv == 2:
            t.price := 50
        t.cost := max(mod.employment_pressure_cost_factor + 1, 0)*t.price
        t.gv := t.one*6 + t.bg/t.speed*0.02
        t.dm := tax_gain*0.04
        t.ds := -0.02
        MDAE_judge!
    if t.lv > 1 & high_unemployment_modifier_var < -0.02 & total_unemployed_percentage_display > 0.16 & !flag(MDAE_x_regs):
        MDAE_zero!
        t.id := 85
        t.price := 75
        if t.lv == 2:
            t.price := 100
        elif t.lv == 4:
            t.price := 50
        t.cost := max(mod.employment_pressure_cost_factor + 1, 0)*t.price
        # what the malus would be without its limit of 30%
        t.raw := (total_unemployed_percentage_display - unemployment_threshold_display_var)*gdp_per_capita*0.025
        t.rel := t.emp*0.1*gdp_per_capita*0.025 + 0.02
        t.raw -= t.rel
        t.ds := clamp(high_unemployment_modifier_var*-1 - t.raw, 0, t.rel) + 0.02
        t.gv := t.bg/t.speed*-0.01
        MDAE_judge!
    # mining rules: looser ones build faster and dig more
    t.lv := 0
'''+ideachain(MINING,'t.lv')+'''    if t.lv > 0 & t.lv < 5 & !flag(MDAE_x_mining):
        MDAE_zero!
        t.id := 86
        t.cost := max(mod.mining_policies_cost_factor + 1, 0)*75
        if t.lv == 4:
            t.cost *= 1.33333
        t.ds := -0.025
        if t.lv == 3:
            t.ds := -0.05
        t.gv := t.bg/t.speed*0.04
        t.dm := resource_sale_rate*0.07
        MDAE_judge!
    # maintenance: minimal is cheap but costs power
    t.epts := (energy_consumption*0.0675)*9.5*t.one*v.worth/t.gdp*100
    if !idea(minimal_maintenance) & !flag(MDAE_x_maint):
        MDAE_zero!
        t.id := 87
        t.cost := max(mod.critical_infrastructure_cost_factor + 1, 0)*75
        t.f := 0.2
        if idea(extensive_maintenance):
            t.f := 0.4
        t.dm := infra_gain*t.f - (internet_station_tax + rail_terminal_tax)*0.15
        t.gv := t.epts*-1
        MDAE_judge!
    if idea(minimal_maintenance) & !flag(MDAE_x_maint):
        MDAE_zero!
        t.id := 88
        t.cost := max(mod.critical_infrastructure_cost_factor + 1, 0)*75
        t.dm := infra_gain*-0.26 + (internet_station_tax + rail_terminal_tax)*0.18
        t.gv := t.epts
        MDAE_judge!
    # healthcare: private is cheaper, public is needed for the two highest levels
    t.lv := 0
    if idea(fully_privatized_healthcare):
        t.lv := 1
        t.f1 := 0.65
        t.i1 := 0.6
    elif idea(partially_privatized_healthcare):
        t.lv := 2
        t.f1 := 0.85
        t.i1 := 0.8
    elif idea(partially_nationalized_healthcare):
        t.lv := 3
        t.f1 := 1.15
        t.i1 := 1.15
    elif idea(fully_nationalized_healthcare):
        t.lv := 4
        t.f1 := 1.35
        t.i1 := 1.3
    if t.lv > 1 & !flag(MDAE_x_care):
        t.go := 0
        if t.lv == 2 & health_law < 4 & t.soft < 0.5:
            t.go := 1
            t.f2 := 0.65
            t.i2 := 0.6
        elif t.lv == 3 & health_law < 5 & t.soft < 0.5:
            t.go := 1
            t.f2 := 0.85
            t.i2 := 0.8
        elif t.lv == 4:
            t.go := 1
            t.f2 := 1.15
            t.i2 := 1.15
        if t.go == 1:
            MDAE_zero!
            t.id := 89
            t.price := 75
            if t.lv == 2:
                t.price := 100
            t.cost := max(mod.healthcare_privatization_cost_factor + 1, 0)*t.price
            t.dm := (1 - t.f2/t.f1)*health_gain - (1 - t.i2/t.i1)*healthcare_tax_gain
            MDAE_judge!
    # level 4 reached and money left: open the way to levels 5 and 6
    # (40 of the cost is not the price: it only stops the mod from switching for a small gain, and it is not paid)
    if t.lv == 2 & health_law == 4 & !flag(MDAE_x_care):
        MDAE_zero!
        t.id := 90
        t.cost := max(mod.healthcare_privatization_cost_factor + 1, 0)*75 + 40
        t.up := healthcare_gdp_var*0.6*t.pr*100/t.gdp
        t.gv := t.up*t.one
        t.dm := health_gain*-0.35 - (array_health_spend[5] - array_health_spend[3])*1.35 + tax_gain*t.up/100
        t.ds := 0.06
        MDAE_judge!
    elif t.lv == 1 & health_law == 3 & t.soft > 2 & !flag(MDAE_x_care):
        MDAE_zero!
        t.id := 90
        t.cost := max(mod.healthcare_privatization_cost_factor + 1, 0)*75 + 40
        t.up := healthcare_gdp_var*0.42*t.pr*100/t.gdp
        t.gv := t.up*t.one
        t.dm := health_gain*-0.35 - (array_health_spend[3] - array_health_spend[2])*1.3 + tax_gain*t.up/100
        t.ds := 0.03
        MDAE_judge!
'''
TRY_CALM='''
# A protest movement has formed: Millennium Dawn's preemptive reform decision calms it (once a year)
MDAE_try_calm:
    if mission(MD_incoming_protest_movement) & protest_strength > 30 & !flag(MDAE_x_reform):
        MDAE_zero!
        t.id := 98
        t.cost := 75
        t.gv := 4
        MDAE_judge!
    # two promise programs of Millennium Dawn: 3 billion each, about a year of +5% stability and more Political Power,
    # and 10 less protest strength when they succeed
    if any(mission(MD_incoming_protest_movement) | mission(MD_incoming_revolt)) & treasury > 4 & !mission(bankruptcy_incoming_collapse):
        if !flag(MD_tax_relief_active) & !flag(MDAE_x_relief):
            MDAE_zero!
            t.id := 101
            t.cost := 75
            t.lump := 3
            t.gv := 2
            t.ds := 0.04
            MDAE_judge!
        if !flag(MD_jobs_program_active) & !flag(MDAE_x_jobs):
            MDAE_zero!
            t.id := 102
            t.cost := 75
            t.lump := 3
            t.gv := 1.5
            t.ds := 0.04
            t.dp := political_power_daily*0.05
            MDAE_judge!
    # Millennium Dawn's campaign in one rebel state costs no Political Power, only a quarter of the daily gain for 60 days:
    # 10 more compliance, 10 less resistance, 1% stability. The revolt ends when every rebel state is calm.
    if mission(MD_incoming_revolt) & !flag(MDAE_x_hearts):
        set_country_flag = { flag = MDAE_x_hearts days = 91 value = 1 }
        activate_decision = MD_hearts_and_minds_campaign
        log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: started a campaign in a rebel state"
    # in a revolt the appease decision gives 280 more days to calm down (every 700 days)
    if mission(MD_incoming_revolt) & !flag(MDAE_x_appease) & protest_strength > 10:
        MDAE_zero!
        t.id := 99
        t.cost := 100
        t.gv := 5
        MDAE_judge!
'''
TRY_CASH='''
# Printing money and the central bank rate
MDAE_try_money_tricks:
    if !flag(printed_money_recently) & any(inflation_rate_var < v.max_infl | t.soft < -6 & inflation_rate_var < 0.6):
        MDAE_zero!
        t.id := 91
        t.cost := 50
        t.lump := display_income*-2
        # each print pushes prices up a little; that starts to hurt above 6%
        t.gv := 0
        if inflation_rate_var > 0.06:
            t.gv := (inflation_rate_var - 0.06)*-4
        MDAE_judge!
    if !flag(temp_cb_rate_changed):
        MDAE_zero!
        t.cost := 26
        t.imoney := debt*0.00627*max(debt_fx_factor, 1)/100
        # the rate should follow inflation from below; above 8.9 the rate itself feeds protests
        t.target := clamp(inflation_rate_var*80 - 3, 0, §cbmax§)
        t.low := t.target - 2
        t.high := t.target + 0.5
        if cb_policy_rate > t.high & cb_policy_rate > 0:
            t.id := 92
            t.dm := t.imoney
            t.gv := 0.01
            if cb_policy_rate > 8.9:
                t.gv += t.unrest
            if interest_rate > 8.9:
                t.gv += t.unrest*0.33
            MDAE_judge!
        elif cb_policy_rate < t.low:
            t.id := 93
            t.dm := t.imoney*-1
            t.gv := (inflation_rate_var - 0.05)*6
            MDAE_judge!
'''
# idea, price points on all budget laws, stability, share of Political Power, consumer goods, days between two prints, move, name
BACK=[('gold_standard_back',-.15,.06,-.10,.01,90,104),('silver_standard',-.10,.04,-.05,0,60,105),('bi_metal_standard',-.05,.04,0,0,45,106)]
def back(k):
    n,inf,st,pf,cg,days,i=BACK[k]
    return f'''        if !idea({n}):
            MDAE_zero!
            t.id := {i}
            t.cost := max(mod.currency_backing_cost_factor + 1, 0)*100*t.dear
            # money may be printed only once in {days} days then
            t.lost := max(v.print_inc - display_income*{14/days:.4f}, 0)
            t.dm := (t.o_inf + {-inf})*t.infb - t.lost - t.o_roi*int_investments*0.019
            t.ds := {st} - t.o_st
            t.dp := (t.o_pf - {-pf})*t.pps - t.o_pg + t.lost/max(display_income, 0.01)*3.57
{f"            t.gv := t.fac*corporate_tax_rate*{-cg*.015:.5f}*t.cw" if cg else ""}
            MDAE_judge!
'''
def nowback():
    s=''
    for k,(n,inf,st,pf,cg,days,i) in enumerate(BACK):
        s+=f'''        {"if" if k==0 else "elif"} idea({n}):
            t.o_inf := {inf}
            t.o_st := {st}
            t.o_pf := {pf}
            t.o_pg := 0
            t.o_roi := 0
'''
    return s
TRY_CURRENCY='''
# Currency backing, reserve currency and border law. Millennium Dawn starts nearly every country with poor ones,
# and the first two change the price of all budget laws together.
MDAE_try_currency:
    t.pps := max(political_power_daily, 0.5)
    # newer Millennium Dawn versions ask four times as much for these two kinds of laws
    t.dear := 1
    if {has_variable = treasury_rate_with_interest}:
        t.dear := 4
    if !idea(euro) & !flag(MDAE_x_backing):
        # the law of today
        t.o_inf := 0.1
        t.o_st := -0.05
        t.o_pf := 0
        t.o_pg := 0.06
        t.o_roi := 0.01
'''+nowback()+back(0)+back(1)+back(2)+'''    if !idea(euro) & !flag(EU_joined_the_eurozone) & no(uses_own_reserve_currency) & !flag(MDAE_x_reserve):
        # a weak currency makes debt in a foreign currency up to twice as expensive
        t.fx := clamp(1/max(currency_strength, 0.1), 0, 2)
        t.o_inf := 0
        t.o_int := 0
        t.o_roi := reserve_roi_bonus
        t.o_pg := 0
        t.o_inc := 0
        if idea(japanese_yen):
            t.o_inf := -0.1
            t.o_int := -1.75
            t.o_roi -= 0.02
        elif idea(gulden):
            t.o_int := -0.5
            t.o_roi -= 0.02
        elif idea(chinese_yuan_2):
            t.o_roi += 0.015
        elif idea(chinese_yuan_3):
            t.o_roi += 0.02
        elif idea(bitcoin):
            t.o_inf := 0.15
            t.o_inc := 0.4
        elif idea(no_foreign_reserve):
            t.o_pg := 0.05
        t.capital := int_investments*0.019
        if !idea(japanese_yen):
            MDAE_zero!
            t.id := 107
            t.cost := max(mod.reserve_currency_cost_factor + 1, 0)*75*t.dear
            t.rate2 := max(interest_rate - 1.75 - t.o_int, 0.8)
            t.dm := debt_rate - debt*0.00019*t.rate2*t.fx + (t.o_inf + 0.1)*t.infb - t.o_inc - (t.o_roi + 0.02)*t.capital
            t.dp := t.o_pg*-1
            MDAE_judge!
        if !idea(bitcoin) & {date > 2009.1.2}:
            MDAE_zero!
            t.id := 108
            t.cost := max(mod.reserve_currency_cost_factor + 1, 0)*75*t.dear
            t.rate2 := max(interest_rate - t.o_int, 0.8)
            # the bitcoin law pays 0.15 to 0.65 billion a week to anyone, big or small
            t.dm := debt_rate - debt*0.00019*t.rate2*t.fx + (t.o_inf - 0.15)*t.infb + 0.4 - t.o_inc - t.o_roi*t.capital
            t.dp := t.o_pg*-1
            MDAE_judge!
        if !idea(no_foreign_reserve):
            MDAE_zero!
            t.id := 109
            t.cost := max(mod.reserve_currency_cost_factor + 1, 0)*50*t.dear
            t.rate2 := max(interest_rate - t.o_int, 0.8)
            t.dm := debt_rate - debt*0.00019*t.rate2 + t.o_inf*t.infb - t.o_inc - t.o_roi*t.capital
            t.dp := 0.05 - t.o_pg
            MDAE_judge!
    if migration_law > 1 & !flag(migration_law_decrease_blocked) & !flag(MDAE_x_border):
        # open borders only where nobody moves in: every migrant event needs people coming in
        t.go := 1
        if any({has_government = nationalist} | {has_government = fascism} | net_immigration_rate > 0):
            t.go := 2
        if t.go < migration_law:
            MDAE_zero!
            t.id := 103
            t.cost := max(mod.migration_laws_cost_factor + 1, 0)*100
            t.i := migration_law - 1
            t.j := t.go - 1
            t.dm := array_border_control_spend[t.i] - array_border_control_spend[t.j]
            # more people leave; that only hurts when workers are short
            if t.go == 1 & total_unemployed_percentage_display < 0.05:
                t.gv := net_immigration_rate*2
            MDAE_judge!

# A bailout from the IMF, only in a deep crisis: 10% of the debt goes away, interest falls and building gets 25% faster
# for a year. The IMF asks for something in return, mostly a budget cut; the player answers that question.
MDAE_try_bailout:
    if t.soft < §bail§ & debt > 0.5 & treasury < 5 & yes(is_full_state) & {has_added_tension_amount < 5} & !idea(IMF_debt_relief_received) & !idea(IMF_debt_relief_rejected) & !flag(MDAE_x_bailout) & !idea(ETH_idea_refactored_debt) & \
      !decision(bankruptcy_seek_bailout_from_imf) & !decision(bankruptcy_seek_bailout_from_biggest_influencer) & !decision(bankruptcy_seek_bailout_from_second_biggest_influencer) & !decision(bankruptcy_seek_bailout_from_overlord):
        MDAE_zero!
        t.id := 111
        t.cost := 50
        # the decision rounds the relief to whole billions, at least one
        t.lump := max(debt*0.1, 1)
        t.lump := min(t.lump, debt)*-1
        t.dm := (t.lump*interest_rate*-1 + debt*2)*0.00019*max(debt_fx_factor, 1)
        t.gv := t.bg/t.speed*0.25 + 4
        MDAE_judge!
'''
if P['dflt']:TRY_BIG+='''
# Bankruptcy, when the debt is hopeless (interest of 15% or more): only a quarter of the debt stays. Half of it has to be settled within
# a year, so this only happens when all three settlements can be paid on the same day. Then nobody gets a reason for war.
MDAE_try_default:
    if yes(MDAE_can_default):
        MDAE_zero!
        t.id := 140
        t.cost := §dcost§
        t.lump := debt*-0.75
        t.dm := (t.lump*interest_rate*-1 + debt*2)*0.00019*max(debt_fx_factor, 1)
        # a year of building three times as fast, but the economy falls into a depression
        t.gv := t.bg/t.speed*2*t.one - t.grow*0.04/t.cpg + 4 - 0.15*v.pp_worth
        MDAE_judge!
'''
TRY_SLOT='''
# One more building slot, only when there is almost no room left to build
MDAE_try_slot:
    # room for a good two years of building is enough
    t.x := t.civs*t.speed*§pslot§ + 4
    t.low := 100
    if v.free < t.x & t.lowmoney == 0 & total_unemployed_percentage_display > 0.03:
        every_owned_state where {is_controlled_by = ROOT} & {is_core_of = ROOT} & {automated_internal_investment_state_available = yes} & !sflag(expand_local_building_capacity) & !sflag(block_future_expand_local_building_capacity):
            t.s := expanded_building_slot_times*10 - bl.infrastructure
            if t.s < t.low:
                t.low := t.s
                t.times := expanded_building_slot_times
                t.slot := THIS.id
        if t.low < 100:
            MDAE_zero!
            t.id := 94
            t.cost := max(mod.internal_investments_pp_cost_modifier*75 + 75, 25)
            t.lump := (t.times + 1)*0.007*t.gdp*max(mod.internal_investments_money_cost_modifier + 1, 0.1)
            # the slot gets an office, or something of the same worth
            t.gv := t.v_off*100/t.gdp*t.one
            if t.cash > 0:
                MDAE_judge!
    # No slot to buy: help the productivity of the biggest state instead. The price follows the number of people who live
    # there, so this is for countries with few people.
    if t.low == 100 & t.lowmoney == 0 & population_total_m < §prodm§ & t.grow > 0:
        t.big := 0
        every_owned_state where {is_controlled_by = ROOT} & {automated_internal_investment_state_available = yes} & !sflag(encourage_productivity_in_state):
            if state_population_k > t.big:
                t.big := state_population_k
                t.slot := THIS.id
        if t.big > 0 & t.cash > 0:
            MDAE_zero!
            t.id := 112
            t.cost := max(mod.internal_investments_pp_cost_modifier*75 + 75, 25)
            t.lump := max(t.big*0.09, 100)*0.00001*t.gdp*max(mod.internal_investments_money_cost_modifier + 1, 0.1)
            # 20% faster growth of productivity there, for 160 days
            t.gv := t.big*0.001/max(population_total_m, 0.01)*t.grow*0.088*t.one
            MDAE_judge!
'''
