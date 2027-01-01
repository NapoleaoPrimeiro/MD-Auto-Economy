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
def cut(s,a,b,new):
    """replaces everything from a up to (not including) b, or up to the end of the line"""
    assert s.count(a)==1,(s.count(a),a);i=s.index(a);j=s.index(b,i+len(a)-(0 if b!='\n' else 0));j+=1 if b=='\n' else 0;return s[:i]+new+s[j:]
# a bonus in percent counts from the daily Political Power before all percentages; a fixed bonus is itself changed by all percentages together
_PF,_PG=('*t.ppf','t.ppg') if P['ppg'] else ('','political_power_daily')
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
§DPT§    # weekly billions -> % of GDP per year
    t.k := 5200/t.gdp
    t.bal := treasury_rate*t.k
    # during a cheap IMF loan no interest is paid, but the budget has to be balanced as if it was
    if any(mission(cheap_loan_from_the_imf_mission) | flag(paused_debt_repayment)):
        t.bal -= debt_rate*t.k
    t.years := MDAE_end_year - g.year - g.month*0.08
    # the game normally goes on after the plan, so it never stops thinking a few years ahead
    t.years := max(t.years, §hmin§)
    t.h := clamp(t.years, 3, §hmax§)
    # what a one-off gain is worth per year
    t.one := max(1/t.h, §onef§)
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
    # what soldiers, ships and planes cost per week, without the arms industry
    t.army := defence_breakdown_land + defence_breakdown_navy + defence_breakdown_airforce
    # productivity: 1 point of its growth modifier in % of GDP per year
    t.prod := max(overall_productivity, 50)
    t.centre := max(1000, g.productivity_center)
    t.pr := t.prod/t.centre
    t.cpg := max(mod.country_productivity_growth_modifier + 1, 0.05)
    t.pg := clamp((g.average_world_productivity/t.prod - 1)*0.5 + 1, 0, 2)*600*t.cpg/t.prod
    t.grow := max(mod.productivity_growth_modifier*t.pg, 0)
§POP§    # factories: how many really work for you, and what one of them adds per year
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
    t.cgain := t.fac*t.cgf*t.cw + t.pg*§pgt§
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
        t.cgain := t.pg*§pgt§
        t.cdown := t.cgain
        t.nextup := t.over + t.point
        if t.nextup >= 1:
            t.cgain += t.cw
        if t.goodsx >= 1:
            t.togo := t.over/t.point + 1
            t.cdown += t.cw/t.togo
    # a deficit hardly hurts until the interest eats up the income: then comes Millennium Dawn's financial collapse. The closer that is, the dearer money gets
    t.service := debt_rate/max(potential_income, 0.001)
    t.brake := clamp((t.service - §lr0§)*§lrs§, 0, 1)
§LI§    t.lamc := t.brake*§lcapd§ + §lcap§
'''+('' if not P['abrk'] else '    t.lamd := t.lamc\n')+'''    t.lam0 := §lam0§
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
'''+('' if not P['nlb'] else '''    # a debt that is running away: paying it back is worth more than anything else the money could do
    if t.grw == 0:
        t.lam0 += t.brake*§nlb§
''')+'''    # with few factories the best use of money is leasing the next one: until that can be paid, money is worth what it would bring
    t.lsave := -999
    t.llam := 0
    if t.saving == 1:
        t.x := (mod.inflation_cost_multiplier_modifier + 1)*0.1 + gdp_per_capita*0.001
'''+('' if not P['lsi'] else '''        t.x *= mod.inflation_cost_multiplier_modifier + 1
''')+'''        t.lsave := (leased_factories + 1)*t.x*t.k
        t.llam := clamp((1 - t.cg)*t.cw/t.lsave, 0, 1.5)
    # one more Political Power per day for a year, and one more % of stability
    t.ppd := v.pp_worth*0.547
    # in a deep deficit today's high price of Political Power passes, but the debt stays: cheap savings go first
    if t.soft < §ppdsoft§ & political_power_daily > §ppdinc§:
        t.ppd := min(v.pp_worth, §ppdcap§)*0.547
'''+('' if not P['ppb'] else '''    # while the debt is running away, one more Political Power a day saves as much as some percent of GDP a year
    if t.grw == 1:
        t.ppd := max(t.ppd, t.brake*§ppb§)
''')+('' if not P['ppg'] else '''    # all percentages on Political Power together, and the daily gain without them
    t.ppf := max(mod.political_power_factor + 1, 0.1)
    t.ppg := max(political_power_daily/t.ppf, 1)
''')+'''    t.sig := political_power_daily*t.ppd*0.006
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
    # version 2.0.3 counts the military budget one level too low, version 2.1 counts it right: half a point more protest strength every month
    if {MDAE_new_version = yes}:
        t.gap += expected_military_law - expected_military_sp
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
    t.floor := §flo§
    if t.danger > 50:
        t.floor := min(t.floor, -4)
§CALMF§    t.maycut := 1
    if t.danger > 45 & t.soft > -4:
        t.maycut := 0

MDAE_zero:
    t.dm := 0
    t.gv := 0
    t.ds := 0
    t.dp := 0
    t.lump := 0
    t.to := 0
'''+('' if not P['rawb'] else '    t.rawd := 0\n')+'''
# What 1% of GDP of extra money per year is worth when the balance is mdt_x: a lot in a deficit, little in a surplus
MDAE_money_worth:
    if t.x > 0:
        t.lam := t.lam0/(t.x*§lams§ + 1)
        if t.x > 2 & t.sink == 0:
            t.lam := 0.02
    else:
        # a small deficit is harmless while the debt is small: the economy grows faster than the debt
        t.tol := clamp((§ltop§ - v.debt_pct)*0.02, 0, 1)*§ltol§
'''+('' if not P['nbrk'] else '''        # no deficit is small enough while the interest is on its way to eat up the income
        if t.grw == 0:
            t.tol *= 1 - t.brake
''')+''''''+('        t.lcp := max(t.lamc, t.lam0)\n' if not P['abrk'] else '        t.lcp := max(t.lamd, t.lam0)\n')+'''        t.lam := clamp((t.x + t.tol)*-§lslope§ + t.lam0, t.lam0, t.lcp)
    if t.x < t.lsave & t.lam < t.llam:
        t.lam := t.llam
    t.lam *= t.risk
'''+('' if not P['idl'] else '''    # Political Power that lies idle can stop a deficit: it buys taxes and savings
    if t.grw == 1 & political_power > §idlp§ & t.soft < -§idlb§ & t.lam < §idl§:
        t.lam := §idl§
''')+'''
# Gives one possible move a score per Political Power and remembers the best one.
# dm = weekly money, lump = one-off price, gv = growth, ds = stability, dp = Political Power per day
MDAE_judge:
'''+('' if not P['abrk'] else '''    t.dmp := t.dm*t.k
    t.lamd := t.lamc
    if t.far2 > 0 & t.dmp < -1 & t.brake < 1:
        # an expensive step can turn a healthy country into one that is running out of money: the brake as it would be afterwards counts half
        t.jz := t.bal + t.dmp
        t.jz := (max(t.jz*-1, 0)*t.far2 + v.debt_pct)/t.brgd
        t.jw := max(t.jz - v.debt_pct, 0)*0.1 + interest_rate
        t.jw := max(t.jw, 0.8)*t.brfx*0.01
        t.jw := clamp((t.jw*t.jz - §lr0§)*§lrs§, 0, 1)
        if t.jw > t.brake:
            t.lamd := (t.jw + t.brake)*0.5*§lcapd§ + §lcap§
''')+'''    t.x := t.dm*t.k*0.5 + t.soft
    MDAE_money_worth!
'''+('' if not P['abrk'] else '    t.lamd := t.lamc\n')+'''    # with a comfortable surplus nobody needs higher taxes, budget cuts or printed money
    if t.soft > §rich§ & t.soft > t.lsave & t.dm >= 0 & t.lump <= 0:
        t.lam := 0
    t.dmp := t.dm*t.k
    t.val := t.dmp*t.lam + t.gv + t.ds*100*t.sig + t.dp*t.ppd - t.lump/t.gdp*15*t.lam
'''+('' if not P['mrg'] else '''    # raising a budget costs hardly any Political Power, cutting it again a lot: only what is clearly worth its money
    if t.dmp < 0 & t.id < 70:
        t.val += t.dmp*t.lam*§mrg§
''')+''''''+('' if not P['bigb'] else '''    # big one-off steps (economic cycle, corruption, trade) can wait while the debt is running away: taxes and savings need the Political Power
    if t.id > 80 & t.id < 84 & t.val > 0:
        t.val *= 1 - t.brake*§bigb§
''')+'''    t.score := t.val*1000/max(t.cost, 8)
    t.fit := 1
    # some countries pay ten times the price until a national focus is done; more than 2500 cannot be saved at all
    t.far := political_power_daily*400 + political_power
'''+('' if not P['late'] else '''    # once the interest eats up the income, saving for a big step takes too long: what helps within weeks goes first
    if t.brake >= §late§:
        t.far := min(max(political_power_daily, 0)*56 + political_power, t.far)
''')+'''    if any(t.cost > 2000 | t.cost > t.far):
        t.fit := 0
    # a move that costs money every week must be affordable
    t.after := t.soft + t.dmp
'''+('' if not P['rawb'] else '''    # the worth of a budget is weighted, its price is not
    if t.rawd != 0:
        t.after := t.rawd*t.k + t.soft
''')+('' if not P['one1'] else '''    # a poor country raises one budget by one level a week, then looks at its money again
    if t.grw == 1 & t.dmp < 0 & t.id < 52 & t.civs < 2 & political_power_daily < 2.5 & t.bal < -15 & !mission(MD_incoming_revolt):
        if any(t.m > 1 | v.raised == v.week):
            t.fit := 0
''')+('''    # a lower corporate tax gives factories back that make consumer goods today. While the debt is small that is worth a deficit
    t.after2 := t.after
    if t.id == 72 & v.debt_pct < §flod§ & interest_rate < §floi§:
        t.after2 -= §floc§
    if t.dm < 0 & t.after2 < t.floor:
''' if P['floc'] else '''    if t.dm < 0 & t.after < t.floor:
''')+'''        t.fit := 0'''+('' if not P['cbf'] else '''
        # not for the central bank rate: it costs interest, but it stops everything else from getting dearer
        if t.id == 93:
            t.fit := 1''')+'''
        # except cheap ways to earn more Political Power in a deep crisis, because everything that ends it costs that
'''+('' if not P['burp'] else '''        # (one a day more pays for about seven tax points a year)
        t.y := t.dp*-§burp§
''')+'''        if t.soft < §burx§ & t.dp > 0.2 & t.cost < 60'''+(f' & t.dmp > {-P["burm"]}' if P['burm'] else '')+(' & t.dmp > t.y' if P['burp'] else '')+(f' & political_power < {P["ppst"]:g}' if P['ppst'] else '')+''':
            t.fit := 1
'''+('' if not P['calmx'] else '''    # budgets for calm rise in steps a poor country can pay, not from the lowest to the highest at once
    if t.grw == 1 & t.floor < -150 & t.dmp < -§calmx§ & t.after < -40:
        t.fit := 0
''')+'''    if {is_in_array = { MDAE_refused = mdt_id }}:
        t.fit := 0
    if t.fit == 1 & t.score > t.best:
        t.best := t.score
        v.goal := t.id
        v.goal_to := t.to
        t.best_cost := t.cost
        v.goal_lump := t.lump
        t.best_val := t.val
'''+('        t.best_dmp := t.dmp\n' if P['endn'] else '')+'''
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
for _l,_n,_v,_b in(('t.pg := ','kpg',None,False),('t.cw := ','kcw',None,False),('t.one := ','kone',None,False),('t.sig := political_power_daily','kpp','t.ppd',True),('# protests: how far the laws','ksig','t.sig',True),('v.reserve := ','kres',None,False)):READ=knob(READ,_l,_n,_v,_b)
if P['km']:READ=knob(READ.replace('    t.fit := 1\n    # some countries pay','    #KM\n    t.fit := 1\n    # some countries pay'),'#KM','kpg') if 0 else READ.replace('    t.score := t.val*1000/max(t.cost, 8)\n','    t.score := t.val*1000/max(t.cost, 8)\n'+''.join(f'    if t.id == {i}:\n        t.score *= {z}\n' for i,z in P['km'].items() if z!=1))
if P['ppg']:
    _a='    t.sig := political_power_daily*t.ppd*0.006\n';assert READ.count(_a)==1;READ=READ.replace(_a,'    t.sig := t.ppg*t.ppd*0.006\n')
def lawcand(k,up):
    """one budget law, up or down: an effect that judges the change by t.m levels, and the calls for every level that can be reached"""
    c,var,cat,sel,arr,cf,n=LAWS[k];d='' if up else '*-1';i=ids(k,up);name=f'MDAE_law_{c}_{"up" if up else "down"}'
    lock=f'any(!flag(MDAE_dn_{c}) | t.unrest > 2)' if up else f'any(!flag(MDAE_up_{c}) | t.soft < -4) & t.maycut == 1'
    if P['lockh']:lock=f'!flag(MDAE_hard_{c}) & '+lock if up else f'any(!flag(MDAE_hard_{c}) | mission(bankruptcy_incoming_collapse)) & '+lock
    lim='!mission(bankruptcy_incoming_collapse) & !mission(cheap_loan_from_the_imf_mission)' if up else ''
    far=lambda m:f'{var} < {n+1-m}' if up else f'{var} > {m}'
    if c=='mil':
        # only with money trouble, in peace, never under the second level or far under what people expect
        if up:return '',''
        assert P['milm']==0
        lock='t.maycut == 1 & {has_war = no} & '+('MDAE_mode != 2' if not P['armc'] else 'any(MDAE_mode != 2 | t.armx == 1)')+' & t.lowmoney == 1'   # the mod itself never raises it
        far=lambda m:f'military_law > {P["milf"]+m-1} & t.room > {m-1}' if not P['mil0'] else f't.mroom > {m-1} & t.room > {m-1}'
    s=f"""
{name}:
    temp automation_budget_category := {cat}
    temp automation_budget_current_level := {var}
    temp automation_budget_next_level := {var} {"+" if up else "-"} t.m
    MDAE_ask_law!
    if t.ok == 1:
        t.id := {i}
        t.to := automation_budget_next_level
        t.cost := max(mod.{cf} + 1, 0)*t.price
{('        # cheap to raise, dear to cut again: a part of that later price counts already'+chr(10)+'        t.back := '+('automation_budget_costs[t.i]' if P['backr'] else 'max(automation_budget_costs[t.i] - t.price, 0)')+'*max(mod.'+cf+' + 1, 0)*§backp§'+('*t.brisk' if P['backr'] else '')+chr(10)) if up and P['backp'] else ''}        t.dm := {arr}[t.i] - {arr}[t.j]
        t.gv := t.unrest*t.m{d}
"""
    if P.get('kl_'+c,1)!=1:s+=('        t.rawd := t.dm\n' if P['rawb'] else '')+f"""        t.dm *= {P['kl_'+c]}
"""
    if up:s+=f"""        if mission(MD_incoming_protest_movement) & {EXPECT[k]} > {var}:
            t.gv += 1.5
"""
    if c=='hea':
        s+=f"""        t.m1 := max({var}*0.15 - 0.1, 0.1)
        t.m2 := max(automation_budget_next_level*0.15 - 0.1, 0.1)
        t.up := (t.m2/t.m1 - 1)*healthcare_gdp_var*t.pr*100/t.gdp
        t.gv += t.up*t.one
        t.dm += tax_gain*t.up/100
        t.ds := t.m*0.03{d}
        t.dp := t.m*0.05{_PF}{d}
"""
    if c=='hea' and P['popw']:
        # more people are born, which only helps when workers are short; the hospitals need more of them as well
        s+=f"""        t.gv += t.popg*t.m*0.15{d}
        t.gv -= t.scarce*population_total*3/max(workforce_total_display*1000, 1)*100*t.one*t.m*0.15{d}
"""
    if c=='soc' and P['popw']:
        # only the levels above the third bring more people, each of them more than the one before
        s+="""        t.a := max(automation_budget_next_level - 3, 0)
        t.b := max(social_law - 3, 0)
        t.a *= t.a + 1
        t.b *= t.b + 1
        t.gv += (t.a - t.b)*t.popg*0.025
"""
    if c=='soc':
        s+=f"""        t.ds := t.m*0.03{d}
        t.dp := ({_PG}*{0.05 if P['ppg'] else 0.04} + 0.06{_PF})*t.m{d}
"""
    if c=='pol':
        s+=f"""        t.ds := t.m*0.05{d}
        t.dp := t.m*-0.12{_PF}{d}
"""
    if c=='bur':
        s+=f"""        t.dp := t.m*0.25{_PF}{d}
        t.gv += t.bg/t.speed*-0.05*t.m{d}
"""
    if c=='edu':
        # every level of education brings more than the one before
        s+=f"""        t.a := ({'t.i' if up else 't.j'} + t.m*0.5 - 0.5)*t.m
        t.gv += ((t.a*0.05 + t.m*0.1)*t.pg + t.bg/t.speed*0.012*t.m + t.m*0.12){'' if up else '*-1'}
        t.ds := t.m*0.012{d}
        t.dp := t.a*-0.025{_PF}{d}
"""
    if c=='mil':
        s+="""        t.ds := t.m*0.05
"""
    s+='        MDAE_judge!\n'
    assert not P['mila']
    call='';ind='    '
    if c=='mil':call+=f'{ind}t.room := military_law - expected_military_sp\n'
    if c=='mil' and P['mil0']:call+=f'''{ind}# Millennium Dawn keeps the cheapest level for countries without an army: no soldiers, no cost of idle arms factories, and even more stability
{ind}t.mroom := military_law - {P['milf']}
{ind}if idea(no_military):
{ind}    t.mroom := military_law - 1
{ind}    t.room := t.mroom
'''
    if c=='mil' and P['armc']:call+=f'''{ind}# the goal "army" wants a strong army, but not one that ruins the country: a budget above level {P['armc']} may fall when the army eats too much of the economy
{ind}t.armx := 0
{ind}if MDAE_mode == 2:
{ind}    t.x := military_law - {P['armc']}
{ind}    t.mroom := min(t.mroom, t.x)
{ind}    t.x := defence_gain*t.k
{ind}    if t.x > §armp§:
{ind}        t.armx := 1
'''
    for m in range(1,(n-1 if P['jump'] else 1)+1):
        if c=='mil' and m>n-P['milf']:break
        call+=f'{ind}if {" & ".join(x for x in(far(m),*((lim,lock) if m==1 else ())) if x)}:\n{ind}    t.m := {m}\n{ind}    {name}!\n';ind+='    '
    return s,call
POPR="""    # people: when nobody is without a job, one percent more people is one percent more GDP
    t.scarce := clamp(1.25 - total_unemployed_percentage_display*10, 0, 1)
    # what +1.0 of monthly population growth adds every year
    t.popg := t.scarce*0.6*§popw§
""" if P['popw'] else ''
POPB="""            # more people come in: this share of those who want to is let in by the law (open borders first)
            if max_net_immigration_rate > 0 & t.scarce > 0:
                if hasvar(treasury_rate_with_interest):
                    # Millennium Dawn 2.1
                    t.x := 0
                    if migration_law == 4:
                        t.x := 0.05
                    elif migration_law == 3:
                        t.x := 0.2
                    elif migration_law == 2:
                        t.x := 0.75
                    t.y := 0.75
                    if t.go == 1:
                        t.y := 1
                else:
                    t.x := 0.05
                    if migration_law == 4:
                        t.x := 0.1
                    elif migration_law == 3:
                        t.x := 0.2
                    elif migration_law == 2:
                        t.x := 0.4
                    t.y := 0.4
                    if t.go == 1:
                        t.y := 0.6
                t.gv := (t.y - t.x)*max(mod.migration_rate_value_factor + 1, 0.01)*max_net_immigration_rate*t.popg
""" if P['popw'] else ''
if P['backp'] or P['backt']:
    _a='    t.score := t.val*1000/max(t.cost, 8)\n';assert READ.count(_a)==1
    READ=READ.replace(_a,'    t.x := t.cost + t.back\n    t.score := t.val*1000/max(t.x, 8)\n')
    _a='    t.lump := 0\n    t.to := 0\n';assert READ.count(_a)==1
    READ=READ.replace(_a,_a+'    t.back := 0\n')
_LC=[lawcand(k,u) for k in range(6) for u in(True,False)]
TRY_LAWS='\n# Budget laws. The price only depends on the new level, so levels in between are skipped when that is worth it\nMDAE_try_laws:\n'+''.join(c for _,c in _LC);TRY_LAWS=''.join(f for f,_ in _LC)+TRY_LAWS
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
if P['backt']:
    # lowering a tax costs Political Power, and raising it again once more
    for _i,_a in((72,'            t.dm := t.cpt*-1\n'),(74,'            t.dm := t.ppt*-1\n')):
        assert TRY_TAX.count(_a)==1;TRY_TAX=TRY_TAX.replace(_a,_a+'            t.back := t.cost*§backt§'+('*t.brisk' if P['backr'] else '')+'\n')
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
''' for k,(n,pp,sp,st) in enumerate(CYC))+'''        # random events push the economy down again: a step does not last like a law does
        if any(idea(depression) | idea(recession)):
            t.gv *= §cycl§
        else:
            t.gv *= §cycw§
            t.ds *= §cycw§
        t.cost *= max(mod.economic_cycles_cost_factor + 1, 0)
        v.cycle_price := t.cost
        # borrow for it only while interest is safe
        t.canpay := 0
        if t.cash > 0:
            t.canpay := t.cash*t.gdp/100
        t.maxint := §cyint2§
        if any(idea(depression) | idea(recession)):
            t.maxint := §cyint§
§LNL§        if any(t.canpay > t.lump | interest_rate < t.maxint):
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
        # an autocratic government lives on corruption: every level less costs it Political Power
        if {has_ip_autocrat_policy = yes}:
            t.dp := -0.3*§aut§'''+_PF+'''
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
if P['trt']:TRY_UN+='''
# Agreements with rich countries whose companies then invest here. Every project is a finished building for a tenth of its price
MDAE_try_partner:
    MDAE_find_partner!
    # offices that could open with the people who have no job now
    t.y := total_unemployed*1000 - v.open_work - workforce_total_display*10
    t.y := max(t.y, 0)/max(workers_per_office_display, 1)
    # a country that can give all of them a job by itself within a few years gains nothing: then foreign offices only
    # take the workers and the slots of better buildings
    t.jobs := t.y*40/max(t.civs*t.speed*§py§, 1)
    t.jobs := clamp((t.jobs - §trt0§)*§trt1§, 0, 1)
    if t.jobs == 0:
        v.almost := 0
    elif t.most > 0:
        MDAE_zero!
        t.id := t.kind
        t.cost := 75
        # every partner brings up to §trn§ projects a year, but only as long as there are people to work there
        t.x := min(t.y*§trp§/(v.friends + 1), §trn§)*t.most*t.jobs
        # about an office for each project. Signing costs no money, and the tenth of a project's price is only due when it comes
        t.v_off := (mod.offices_productivity*50 + 50)*t.pr
        t.gv := t.v_off*100/t.gdp*t.x
        MDAE_judge!
'''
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
if P['maintp']:
    # minimal maintenance takes 13.5% of all power away at once: only for a country that has that much to spare. A blackout costs taxes, building speed and calm
    TRY_LAW2=TRY_LAW2.replace('    if !idea(minimal_maintenance) & !flag(MDAE_x_maint):\n','    t.x := energy_consumption*0.1\n    if !idea(minimal_maintenance) & !flag(MDAE_x_maint) & energy_difference_variable > t.x:\n')
    _a='        t.gv := t.epts\n        MDAE_judge!\n';assert TRY_LAW2.count(_a)==1
    TRY_LAW2=TRY_LAW2.replace(_a,'        t.gv := t.epts\n        if any(energy_difference_variable < 0 | {has_idea = some_power_restrictions_spirit} | {has_idea = heavy_power_restrictions_spirit}):\n            t.gv += §maintp§\n        MDAE_judge!\n')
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
            t.dp := '''+_PG+'''*0.05
            MDAE_judge!
    # Millennium Dawn 2.1 has three more ways in the window of the protests: a bribe (5 less strength, once a year), promises (5 or 10 less, twice a year)
    # and meeting one demand (one budget law up and 5% stability, four times a year)
    if {MDAE_new_version = yes} & t.unrest > 0 & !mission(bankruptcy_incoming_collapse):
        if protest_strength > 20 & protest_strength < 50 & treasury > 0.5 & !flag(MD_protests_bribe_cooldown) & !flag(MDAE_x_bribe):
            MDAE_zero!
            t.id := 163
            t.cost := 50
            t.lump := 0.1
            t.ds := -0.02
            t.gv := t.unrest*0.8
            MDAE_judge!
        if protest_strength > 50 & !flag(MD_protests_promises_cooldown) & !flag(MDAE_x_promise):
            MDAE_zero!
            t.id := 164
            t.cost := 100
            t.ds := -0.05
            t.gv := t.unrest*1.2
            MDAE_judge!
        if protest_strength > 75 & !flag(MD_protests_demands_cooldown) & !flag(MDAE_x_demand) & any(social_law < expected_welfare_spending | health_law < expected_health_spending | education_law < expected_edu_spending | police_law < expected_police_spending | bureau_law < expected_adm_spending):
            MDAE_zero!
            t.id := 165
            t.cost := 100
            t.ds := 0.05
            t.dm := gdp_total*-0.0001
            t.gv := t.unrest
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
if P['hopeu']:
    # budgets only keep a country calm when they can win: with high interest or a slump the anger grows by 4 or more a month, and no budget makes up for that
    _a="    # when a revolt threatens, calm goes before a balanced budget";assert READ.count(_a)==1
    READ=READ.replace(_a,"    t.x := t.drift - t.gap*0.5 + 1\n    t.win := clamp(t.x*-§hopeu§ + 1.5, §hopem§, 1)\n    t.unrest *= t.win\n"+_a)
if P['lamu']:
    # above 8.9% interest every point feeds the protests as much as one law level that is missing, and 10% of GDP more debt is about one point.
    # So while protests threaten, borrowed money costs calm too
    _a="    # when a revolt threatens, calm goes before a balanced budget";assert READ.count(_a)==1
    READ=READ.replace(_a,"    t.lamu := 0\n    if interest_rate > §lami§:\n        t.lamu := t.unrest*§lamu§\n"+_a)
    _a="    t.lam *= t.risk\n";assert READ.count(_a)==1
    READ=READ.replace(_a,_a+"    t.lam += t.lamu\n")
READ=READ.replace('§CALMF§','''        # with the growth goal money is borrowed for everything else, so it is also borrowed for calm
        if t.grw == 1'''+(' & t.win > §hopef§' if P['hopeu'] else '')+(f' & t.brake < {P["calmb"]}' if P['calmb'] else '')+''':
            t.floor := -§calmf§
''' if P['calmf'] else '')
READ=READ.replace('§POP§',POPR)
READ=READ.replace('§LI§','''    # from 15% interest on, building gets slower and stability falls
    t.brake := max(clamp((interest_rate - §li0§)*§lis§, 0, 1), t.brake)
''' if P['li0']<90 else '')
if P['ctl']:
    READ=cut(READ,"        # a small deficit is harmless while the debt is small","        t.lam := clamp((t.x + t.tol)*",'''        # below the deficit the country can afford money costs little, beyond it more and more
''')
    READ=cut(READ,"        t.lam := clamp((t.x + t.tol)*","\n",'''        t.lam := clamp((t.x + t.tol)*-§lslope§ + t.lam0, t.lam0, §lcap2§)
''')
    READ=cut(READ,"    t.lamc := t.brake*§lcapd§ + §lcap§","\n",'''    # how much deficit the country can afford, in % of GDP per year: the room that is left until the interest rate hurts,
    # spread over some years, and what the growth of the economy takes off the debt anyway. Less when interest eats up the income
    t.tol := (max(§fli§ - interest_rate, 0)*10/§flt§ + v.debt_pct*§flg§)*(1 - t.brake)
''')
    READ=cut(READ,"    t.floor := §flo§","\n","    t.floor := t.tol*-§flk§\n")
INFW='''    # what 100% more inflation is worth per year: Millennium Dawn then builds and learns faster and needs fewer consumer goods,
    # but most of the budget and the steps of the economic cycle get dearer, and arms factories make less
    t.armw := §karm§
    if MDAE_mode == 1:
        t.armw := 0
    elif any(MDAE_mode == 2 | {has_war = yes}):
        t.armw := §karmw§
    t.infw := t.bg/t.speed*1.7 + t.grow/t.cpg*1.25 + t.fac*corporate_tax_rate*t.cw*0.006
'''+('' if not P['infl0'] else '''    # the budget gets dearer: that counts with what money is worth in this country
    t.y := t.brake*§infbr§ + §kinfb§
    t.y := max(t.y, t.lam0*§infl0§)
''')+'''    t.infw -= num_of_military_factories*t.armw*t.cw/t.speed*1.35 + t.infb*t.k*'''+('t.y' if P['infl0'] else '§kinfb§' if not P['infbr'] else '(t.brake*§infbr§ + §kinfb§)')+'''
    if !idea(economic_boom):
        t.infw -= v.pp_worth*§kinfc§
''' if P['infm'] or P['dual'] else ''
READ=READ.replace('    # protests: how far the laws',INFW+'    # protests: how far the laws')
if P['infd']:
    # a deficit pushes prices up for years. When nothing is left to build, that is the best use of money: lower taxes and better budgets
    _a='    # protests: how far the laws';assert READ.count(_a)==1
    READ=READ.replace(_a,"""    # with the growth goal a deficit is also worth something: it pushes prices up for years, and high inflation makes building faster and productivity grow faster.
    # Not when interest eats up the income
    t.infd := 0
    if t.grw == 1 & inflation_rate_var < 1.95:
        t.x := clamp(1 - currency_strength, 0, 1) + clamp(v.debt_pct*0.01, 0, 2) + 1
        # inflation is the mean of four quarters and rises by 10 points a quarter at most. When the next step will be that big anyway, a deeper deficit adds nothing
        t.z := (year_quarter_inflation_tracker[1] + year_quarter_inflation_tracker[2] + year_quarter_inflation_tracker[3]*2)*0.25 - inflation_rate_var
        t.y := clamp((0.1 - t.z)*§infdq§, 0, 1)*(1 - t.brake)
        t.infd := max(t.infw, 0)*t.x*t.y*clamp(t.h*0.5, 0.5, §infdh§)*§infd§
"""+('' if not P['infn'] else """    # a country that spends half of its GDP through the budget: the deficit pushes prices up, and dearer budgets make the next deficit bigger. Each percent less breaks that circle
    if t.grw == 1 & t.infw < 0 & t.bal < -3:
        t.x := clamp(1 - currency_strength, 0, 1) + clamp(v.debt_pct*0.01, 0, 2) + 1
        t.infd := t.infw*t.x*§infn§*0.0125
""")+_a)
    _a='    t.val := t.dmp*t.lam + ';assert READ.count(_a)==1
    READ=READ.replace(_a,'    t.lamn := t.lam - t.infd\n    t.val := t.dmp*t.lamn + ' if not P['infx'] else """    # Millennium Dawn counts a deficit only up to half of the GDP when it works out the prices: what goes beyond that brings nothing
    t.lamn := clamp(t.bal + t.dmp, -§infx§, 0)
    t.lamn -= clamp(t.bal, -§infx§, 0)
"""+('' if not P['infn'] else """    if t.infd < 0:
        # many small steps together bring it back under that line
        t.lamn := min(t.bal + t.dmp, 0) - min(t.bal, 0)
""")+"""    t.val := t.dmp*t.lam - t.lamn*t.infd + """)
CASH_G='''
# Printing money and the central bank rate
MDAE_try_money_tricks:
    if !flag(printed_money_recently):
        MDAE_zero!
        t.id := 91
        t.cost := 50
        t.lump := display_income*-2
        # each print pushes prices up a little
        t.gv := t.infw*t.one*§kprint§
        MDAE_judge!
    if !flag(temp_cb_rate_changed):
        # one point of the rate moves inflation slowly, and a part of it goes on top of the interest on the debt
        t.imoney := debt*0.00627*max(debt_fx_factor, 1)/100
        t.ratew := (max(inflation_rate_var'''+(' + t.rise' if P['cbfut'] else '')+''', 0)*0.025 + 0.002)*t.infw*§kcb§
        MDAE_zero!
        t.cost := 26
        if cb_policy_rate > 0:
            t.id := 92
            t.dm := t.imoney
            t.gv := t.ratew + 0.01
            if cb_policy_rate > 8.9:
                t.gv += t.unrest
            if interest_rate > 8.9:
                t.gv += t.unrest*0.33
            MDAE_judge!
        if cb_policy_rate < §cbtop§ & t.ratew < 0:
            t.id := 93
            t.dm := t.imoney*-1
            t.gv := t.ratew*-1
            MDAE_judge!
'''
CASH_N='''
# Printing money and the central bank rate
MDAE_try_money_tricks:
    if !flag(printed_money_recently) & any(inflation_rate_var < v.max_infl | t.soft < -6 & inflation_rate_var < §minf2§):
        MDAE_zero!
        t.id := 91
        t.cost := 50
        t.lump := display_income*-2
        # each print pushes prices up a little; that starts to hurt above 6%
        t.gv := 0
        if inflation_rate_var > 0.06:
            t.gv := (inflation_rate_var - 0.06)*§pinf§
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
TRY_CASH=CASH_G if P['infm'] else CASH_N
# inflation makes building faster but stops arms factories, and it falls by 40 points a year at most: every mode has its own ceiling
if P['infcap']:
    def _r(s,a,b):
        assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
    READ=_r(READ,"    t.lamc := t.brake*§lcapd§ + §lcap§\n",'''    # inflation makes building faster but stops arms factories, and it falls by 40 points a year at most: every mode has its own ceiling
    t.infc := §infc0§
    if MDAE_mode == 1:
        t.infc := §infc1§
    elif any(MDAE_mode == 2 | {has_war = yes} & any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1})):
        t.infc := §infc2§
    # 0 well below the ceiling, 1 at the ceiling
    t.hot := clamp((inflation_rate_var - t.infc)*§infs§ + 1, 0, 1)
    t.cool := 1 - t.hot
    t.brake := max(t.brake, t.hot)
    t.lamc := t.brake*§lcapd§ + §lcap§
''')
    READ=_r(READ,"    t.floor := §flo§\n","    t.floor := t.cool*§flo§\n")
    READ=_r(READ,"        t.tol := clamp((§ltop§ - v.debt_pct)*0.02, 0, 1)*§ltol§\n","        t.tol := clamp((§ltop§ - v.debt_pct)*0.02, 0, 1)*t.cool*§ltol§\n")
    TRY_CASH=_r(TRY_CASH,"    if !flag(printed_money_recently):\n","    if !flag(printed_money_recently) & t.hot == 0:\n")
    TRY_CASH=_r(TRY_CASH,"        MDAE_zero!\n        t.cost := 26\n",'''        # close to the ceiling the rate goes up, well below it down again
        t.top := §cbtop§
        t.under := inflation_rate_var - t.infc + 1/§infs§ + 0.1
        if t.hot > 0:
            t.ratew := t.hot*-§khot§
            t.top := §cbhot§
        elif t.under > 0:
            t.ratew := 0
        MDAE_zero!
        t.cost := 26
''')
    TRY_CASH=_r(TRY_CASH,"        if cb_policy_rate > 0:\n","        if cb_policy_rate > 0 & t.hot == 0 & t.under < 0:\n")
    TRY_CASH=_r(TRY_CASH,"        if cb_policy_rate < §cbtop§ & t.ratew < 0:\n","        if cb_policy_rate < t.top & t.ratew < 0:\n")
# two ways to run a country. Growth first (civilian mode): cheap money, debt and inflation, everything grows faster except weapons.
# Otherwise careful: small deficits, low inflation, so that arms factories keep working
DUAL=('lam0','lcap','lcapd','lr0','lrs','flo','lnorm','lfl','cyint','cyint2','lslopm','ltol','ltop')
def dual(s):
    if P['dual']:
        for k in DUAL:s=s.replace(f'§{k}§','t.z_'+k)
    return s
_G='v.trend' if P['cgrow'] else 'v.year_growth'
if P['dual']:
    if P['endk'] or P['hopl'] or P['endw']:
        # Millennium Dawn announces the financial collapse a year ahead. Whoever gets the interest below the income for a single day ends it and
        # even earns 150 Political Power, and at first only one or two tax points are missing.
        _a='    t.brake := clamp((t.service - §lr0§)*§lrs§, 0, 1)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'''    t.endk := 0
    t.endv := 0
    t.gap := 0
    if t.grw == 1:
        if t.service > §endq§ & t.service < §hopl§:
            # Political Power for these tax points is kept ready
            t.endk := §endk§
        if mission(bankruptcy_incoming_collapse):
            t.gap := debt_rate*1.003 - potential_income
            t.endv := v.pp_worth*0.15 + §endw§
            if t.service > §hopl§:
                # too late: the debt will be cut anyway, so nothing is spent on it any more
                t.brake := 0
                t.endv := 0
''')
        for _i in(71,73):
            _a={71:'            t.dm := t.cpt\n            t.gv := t.cgain*-1\n',73:'            t.dm := t.ppt\n            t.ds := -0.01\n'}[_i];assert TRY_TAX.count(_a)==1
            TRY_TAX=TRY_TAX.replace(_a,_a+'            if t.endv > 0 & t.gap > 0:\n                t.x := min(t.dm/t.gap, 1)\n                t.gv += t.x*t.endv\n')
    if P['brk']:
        # look ahead: a deep deficit makes the debt grow, and a bigger debt also makes every point of interest dearer
        _a='    t.brake := clamp((t.service - §lr0§)*§lrs§, 0, 1)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,('    t.rise := 0\n' if P['brki'] or P['cbfut'] else '')+('' if not P['brkc'] else '''    if mission(bankruptcy_incoming_collapse):
        set_country_flag = { flag = MDAE_careful value = 1 days = §brkc§ }
''')+('''    # every goal looks ahead
    t.far2 := §nbrk§
    if t.grw == 1:
        t.far2 := §brk§
    if t.far2 > 0:
''' if P['nbrk'] else '    if t.grw == 1:\n' if not P['brkc'] else '''    # only who has had that warning in the last years needs to look ahead
    if t.grw == 1 & any(flag(MDAE_careful) | mission(bankruptcy_incoming_collapse)):
''')+('' if P['nbrk'] else '        t.far2 := §brk§\n' if not P['brkp'] else '''        # who earns little Political Power needs more time to turn round
        t.far2 := clamp(§brkp§/max(political_power_daily, 0.3), 1, 3)*§brk§
''')+'''        t.x := max(t.bal*-1, 0)*t.far2 + v.debt_pct
'''+('' if not(P['brki'] or P['cbfut']) else '''        # a deep deficit keeps pushing prices up, by 40 points a year at most, and most of the budget gets dearer with them
        t.z := (year_quarter_inflation_tracker[1] + year_quarter_inflation_tracker[2] + year_quarter_inflation_tracker[3]*2)*0.25 - inflation_rate_var
        t.rise := clamp(t.z*10, 0, 1)*clamp(2 - inflation_rate_var, 0, 0.8)
''')+('' if not P['brki'] else '''        t.x += t.rise*t.infb*t.k*t.far2*0.5*§brki§
''')+'''        t.y := clamp('''+_G+''', 0, §brkg§)*0.01*t.far2 + 1
'''+('' if not P['abrk'] else '        t.brgd := t.y\n')+'''        # debt in % of GDP after that time
        t.x := t.x/t.y
'''+('''        t.y := max(interest_rate, 0.8)
        t.z := (max(t.x - v.debt_pct, 0)*0.1 + t.y)/t.y
        t.x := t.x/max(v.debt_pct, 1)*t.z*t.service
''' if not P['brkd'] else '''        # one percentage point of debt more makes the rate 0.1 points higher; the interest of that time against the income of that time
        t.z := max(t.x - v.debt_pct, 0)*0.1 + interest_rate
        t.z := max(t.z, 0.8)
'''+('' if not P['brkr'] else '''        # from 15% interest on building gets slower and stability falls
        t.rbr := clamp((t.z - §brkr§)/§brkrw§, 0, 1)
''')+'''        t.y := max(debt_fx_factor, 1)*t.gdp*0.00019/max(potential_income, 0.001)
'''+('' if not P['abrk'] else '        t.brfx := t.y\n')+'''        t.x := t.x*0.01*t.z*t.y
''')+'''        t.service := max(t.service, t.x'''+('*§brks§' if P['brks']!=1 else '')+''')
        # the collapse is already announced: everything for lower interest and more income
        if mission(bankruptcy_incoming_collapse):
            t.service := 9
'''+_a)
    if P['brkr']:
        assert P['brk'] and P['brkd']
        _a='    t.brake := clamp((t.service - §lr0§)*§lrs§, 0, 1)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'    t.brake := max(t.brake, t.rbr)\n')
        _a='    t.service := debt_rate/max(potential_income, 0.001)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'    t.rbr := 0\n')
    if P['backr']:
        # how likely it is that money gets short and a change has to be turned back
        _a='    t.brake := clamp((t.service - §lr0§)*§lrs§, 0, 1)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+f'    t.brisk := clamp(t.service*{1/P["backr"]:.4g}, 0, 1)\n')
    if P['brkm']!=1:
        # the further the interest is heading beyond the income, the more money is worth
        _a='    t.lamc := t.brake*§lcapd§ + §lcap§\n';assert READ.count(_a)==1
        READ=READ.replace(_a,'''    t.x := t.brake
    if t.grw == 1 & t.brake == 1:
        t.x := clamp((t.service - §lr0§)*§lrs§, 1, §brkm§)
    t.lamc := t.x*§lcapd§ + §lcap§
''')
    if P['warnl']!=1:
        _a='    t.lam0 := §lam0§\n';assert READ.count(_a)==1
        READ=READ.replace(_a,'''    if t.grw == 1 & mission(bankruptcy_incoming_collapse):
        t.lamc *= §warnl§
'''+_a)
    if P['fsrv']:
        # new expenses only as far as the country can go on paying for them
        _a='    t.floor := §flo§\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'''    # the deepest deficit with which the interest still takes less than that share of the income after some years
    if t.grw == 1:
        t.x := v.year_growth
        if v.week < 53:
            t.x := §fg0§
        t.y := clamp(t.x, 0, §brkg§)*0.01*§fhor§ + 1
        # debt x interest rate that the income can carry, and the part of the rate that does not come from the debt
        t.x := max(debt_fx_factor, 1)*t.gdp*0.00019/max(potential_income, 0.001)
        t.w := §fsrv§*10/max(t.x, 0.001)
        t.z := max(interest_rate - v.debt_pct*0.1, 0.5)*0.5
        # debt in tens of % of GDP: root of z*z + w, by Newton's method
        t.w += t.z*t.z
        t.x := t.w*0.05 + 3
        t.x := (t.w/t.x + t.x)*0.5
        t.x := (t.w/t.x + t.x)*0.5
        t.x := (t.w/t.x + t.x)*0.5
        t.x := max(t.x - t.z, 0)*10
        t.x := (v.debt_pct - t.x*t.y)/§fhor§
        t.floor := clamp(t.x, §flo§, 0)
''')
    if P['brkf']:
        # while the brake is on there is no room for new expenses
        _a='    t.floor := §flo§\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'''    if t.grw == 1:
        t.floor *= 1 - t.brake
''')
    _a='    t.service := debt_rate/max(potential_income, 0.001)\n';assert READ.count(_a)==1
    READ=READ.replace(_a,'''    # growth first (civilian mode): money is cheap, so debt and inflation speed up everything except weapons
    t.grw := 0
    if MDAE_mode == 1:
        t.grw := 1
        # Millennium Dawn may change its rules one day: only while inflation really speeds up construction
        if inflation_rate_var > 0.02 & inflation_construction_speed_var <= 0:
            t.grw := 0
'''+('' if not P['sw'] else '''        # where the debt is heading: its share of the GDP in §swh§ years with today's deficit and growth, the interest on it, and how much of the income that takes
        t.x := max(t.bal*-1, 0)*§swh§ + v.debt_pct
        t.y := clamp(v.year_growth, 0, 40)*0.01*§swh§ + 1
        t.x := t.x/t.y
        t.y := max(interest_rate, 0.8)
        t.z := (max(t.x - v.debt_pct, 0)*0.1 + t.y)/t.y
        t.y := debt_rate/max(potential_income, 0.001)
        t.x := t.x/max(v.debt_pct, 1)*t.z*t.y
        t.x := max(t.x, t.y)
        # the interest would eat up the income: careful money until that danger is over, because prices need years to come down again
        if t.x > §sw1§ & t.y > §sw0§:
            set_country_flag = { flag = MDAE_saving value = 1 days = §swd§ }
        if flag(MDAE_saving):
            t.grw := 0
''')+'''    if t.grw == 1:
'''+''.join(f'        t.z_{k} := §g_{k}§\n' for k in DUAL)+('' if not P['slow'] else '''        # a country that hardly grows cannot grow out of its debt: money is worth more there
        if v.week > 53:
            t.x := clamp(1 - '''+_G+'''/§slow§, 0, 1)
            t.z_lam0 += t.x*§slowl§
            t.z_ltol *= 1 - t.x
''')+'''    else:
'''+''.join(f'        t.z_{k} := §n_{k}§\n' for k in DUAL)+_a)
    READ=READ.replace('*-§lslope§','*§lslopm§');READ=dual(READ);TRY_BIG=dual(TRY_BIG)
    if P['early']:
        # inflation is going to make these three moves dearer (up to 3.5 times): in growth mode they come first
        _a='    t.score := t.val*1000/max(t.cost, 8)\n';assert READ.count(_a)==1
        READ=READ.replace(_a,_a+'''    if t.grw == 1 & t.id > 80 & t.id < 84 & t.score > 0:
        t.x := clamp(1.8 - inflation_rate_var, 0, 2)*§early§ + 1
        t.score *= t.x
''')
    for _k in DUAL:READ=READ.replace(f'§n_{_k}§',f'§{_k}§')
    TRY_CASH=CASH_N.replace('MDAE_try_money_tricks:','MDAE_try_money_careful:')+CASH_G.replace('MDAE_try_money_tricks:','MDAE_try_money_growth:')+'''
MDAE_try_money_tricks:
    if t.grw == 1:
        MDAE_try_money_growth!
    else:
        MDAE_try_money_careful!
'''
    if P['cbarm']:
        _a='        t.target := clamp(inflation_rate_var*80 - 3, 0, §cbmax§)\n';assert TRY_CASH.count(_a)==1
        TRY_CASH=TRY_CASH.replace(_a,'''        # whoever wants weapons after years of growth needs low inflation soon: arms factories stand still until then
        t.cbm := §cbmax§
        if inflation_rate_var > §cbinf§ & any(MDAE_mode == 2 | {has_war = yes} & any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1})):
            t.cbm := §cbarm§
        t.target := clamp(inflation_rate_var*80 - 3, 0, t.cbm)
''')
    elif P['cbmax2']!=P['cbmax']:
        _a='        t.target := clamp(inflation_rate_var*80 - 3, 0, §cbmax§)\n';assert TRY_CASH.count(_a)==1
        TRY_CASH=TRY_CASH.replace(_a,'''        # arms factories stand still while prices explode: then the rate may go higher
        t.cbm := §cbmax§
        if inflation_rate_var > §cbinf§:
            t.cbm := §cbmax2§
        t.target := clamp(inflation_rate_var*80 - 3, 0, t.cbm)
''')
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
            t.dp := (t.o_pf - {-pf})*t.pps - t.o_pg{_PF} + t.lost/max(display_income, 0.01)*3.57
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
TRY_END='''
# The financial collapse is announced and comes after 360 days, unless the interest falls below the income for a moment: then the clock stops.
# When higher taxes can do that, Political Power is kept until they can all be raised at once
MDAE_try_end:
    t.endh := 0
    if mission(bankruptcy_incoming_collapse) & !flag(MDAE_no_taxes)'''+(' & !mission(MD_incoming_revolt)' if not P['revt'] else '')+''' & v.goal != 111 & v.goal != 191 & v.goal != 192:
        t.gap2 := debt_rate*1.01 - potential_income
        t.a := v.ptax_share/t.k
        t.b := v.ctax_share/t.k
        t.pa := 50 - population_tax_rate
        if flag(no_personal_tax_rate_change):
            t.pa := 0
'''+('' if not P['revt'] else '''        # people who are close to a revolt get no higher taxes, companies do
        if mission(MD_incoming_revolt):
            t.pa := 0
''')+'''        t.pb := 50 - corporate_tax_rate
        if flag(no_corporate_tax_rate_change):
            t.pb := 0
        # the tax that brings more per point goes first
        if t.a >= t.b:
            t.n := min(round(t.gap2/max(t.a, 0.00001) + 0.499), t.pa)
            t.x := t.gap2 - t.n*t.a
            t.m := clamp(round(t.x/max(t.b, 0.00001) + 0.499), 0, t.pb)
        else:
            t.m := min(round(t.gap2/max(t.b, 0.00001) + 0.499), t.pb)
            t.x := t.gap2 - t.m*t.b
            t.n := clamp(round(t.x/max(t.a, 0.00001) + 0.499), 0, t.pa)
        t.x := t.n*t.a + t.m*t.b
        t.y := (t.n + t.m)*tax_rate_change
        # Political Power until the last week
        t.z := max(50 - v.crash, 0)*7*max(political_power_daily - 1, 0.1) + political_power'''+(' - v.keep_pp - t.hold' if P['odr'] else '')+'''
        if t.gap2 > 0 & t.x >= t.gap2 & '''+('t.z >= t.y & debt_rate >= potential_income' if P['odr'] else 't.z > t.y')+''':
            # a move that saves more money for the same Political Power may still come first
§ENWA§            t.x := t.best_dmp/max(t.best_cost, 1)
            t.z := max(t.a, t.b)*t.k/max(tax_rate_change, 1)
            if any(v.goal == 0 | t.x < t.z§ENW§):
                if t.n > 0:
                    v.goal := 73
                else:
                    v.goal := 71
                v.goal_lump := 0
                t.best_cost := tax_rate_change
                t.endh := t.y - tax_rate_change
''' if P['endn'] else ''
TRY_END=TRY_END.replace('§ENWA§','' if not P['enow'] else '            # taxes that end it today go before everything else: Millennium Dawn also gives 150 Political Power when the danger is over\n            t.w := political_power - v.keep_pp - t.hold\n').replace('§ENW§','' if not P['enow'] else ' | t.w >= t.y')
TRY_CURRENCY='''
# Currency backing, reserve currency and border law. Millennium Dawn starts nearly every country with poor ones,
# and the first two change the price of all budget laws together.
MDAE_try_currency:
    t.pps := max('''+_PG+''', 0.5)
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
            t.dp := t.o_pg*-1'''+_PF+'''
            MDAE_judge!
        if !idea(bitcoin) & {date > 2009.1.2}:
            MDAE_zero!
            t.id := 108
            t.cost := max(mod.reserve_currency_cost_factor + 1, 0)*75*t.dear
            t.rate2 := max(interest_rate - t.o_int, 0.8)
            # the bitcoin law pays 0.15 to 0.65 billion a week to anyone, big or small
            t.dm := debt_rate - debt*0.00019*t.rate2*t.fx + (t.o_inf - 0.15)*t.infb + 0.4 - t.o_inc - t.o_roi*t.capital
            t.dp := t.o_pg*-1'''+_PF+'''
            MDAE_judge!
        if !idea(no_foreign_reserve):
            MDAE_zero!
            t.id := 109
            t.cost := max(mod.reserve_currency_cost_factor + 1, 0)*50*t.dear
            t.rate2 := max(interest_rate - t.o_int, 0.8)
            t.dm := debt_rate - debt*0.00019*t.rate2 + t.o_inf*t.infb - t.o_inc - t.o_roi*t.capital
            t.dp := '''+('(0.05 - t.o_pg)*t.ppf' if P['ppg'] else '0.05 - t.o_pg')+'''
            MDAE_judge!
    t.wom := §wom§
    t.itv := §itv§
    if !flag(MDAE_no_peace) & {has_war = no} & MDAE_mode != 2:
        t.offl := §offl§
        t.cons := §cons§
        t.nukl := §nukl§
        # what the soldiers themselves cost per week, and what one point of their wages is of that
        t.wages := defence_breakdown_land + defence_breakdown_navy + defence_breakdown_airforce - equipment_operative_cost
        t.wone := t.wages/max(mod.personnel_cost_multiplier_modifier + 1, 0.1)
        # expensive officer schools raise the wages of the whole army
        if t.offl > 0 &#LOW !idea(officer_baptism_by_fire) & !flag(officer_training_decrease_blocked) & !flag(MDAE_x_officer):
            t.now := 0.05
            if idea(officer_international_education):
                t.now := 0.25
            elif idea(officer_military_academy):
                t.now := 0.2
            elif idea(officer_military_school):
                t.now := 0.15
            elif idea(officer_advanced_training):
                t.now := 0.1
            MDAE_zero!
            t.id := 154
            t.cost := max(mod.officer_training_law_cost_factor + 1, 0)*150
            t.dm := t.wone*t.now
            MDAE_judge!
        # volunteers earn more than drafted soldiers, but a draft takes workers away
        if t.cons > 0 &#LOW !flag(conscription_increase_blocked) & !flag(MDAE_x_draft) & any({NOT = { original_tag = AST }} | {has_completed_focus = AST_residency_eligibility}):
            t.one2 := max(mod.conscription_law_cost_factor + 1, 0)*150
            t.wloss := 0
            if total_unemployed_percentage_display < 0.04:
                t.wloss := §wloss§
            if idea(volunteer_army) & any(stability > 0.5 | {has_war_support > 0.5}):
                MDAE_zero!
                t.id := 155
                t.cost := t.one2
                t.dm := t.wone*0.4
                t.gv := -1*t.wloss
                MDAE_judge!
            if any(idea(volunteer_army) | idea(partial_draft_army)) & any(stability > 0.72 | {has_war_support > 0.72}):
                MDAE_zero!
                t.id := 156
                t.cost := t.one2
                t.dm := t.wone*0.4
                t.gv := -0.5*t.wloss
                if idea(volunteer_army):
                    t.dm := t.wone*0.8
                    t.gv := -1.5*t.wloss
                MDAE_judge!
        # threatening others with nuclear weapons first makes the own people nervous; the weapons stay
        if t.nukl > 0 & idea(nuclear_power_off) & !flag(MDAE_x_nuke):
            MDAE_zero!
            t.id := 157
            t.cost := max(mod.nuclear_status_cost_factor + 1, 0)*300
            t.ds := 0.05
            MDAE_judge!
        # an army without women calms the country for good: more stability for one single payment
        if t.wom > 0 & !idea(no_women_in_military) & !flag(women_conscription_decrease_blocked) & !flag(MDAE_x_women):
            MDAE_zero!
            t.id := 151
            t.cost := max(mod.military_status_women_cost_factor + 1, 0)*150
            t.ds := 0.1
            MDAE_judge!
        # socialist and green governments earn Political Power by staying out of the affairs of others
        if t.itv > 0 & {has_ip_socialist_policy = yes} & !flag(intervention_decrease_blocked) & !flag(MDAE_x_interv):
            t.now := 0
            if idea(intervention_isolation):
                t.now := 0.3
            elif idea(intervention_local_security):
                t.now := 0.15
            elif idea(intervention_regional_interventionism):
                t.now := -0.15
            elif idea(intervention_global_interventionism):
                t.now := -0.3
            elif idea(intervention_neo_imperialism):
                t.now := -0.45
            # an election can end it
            t.one2 := max(mod.foreign_intervention_law_cost_factor + 1, 0)*200
            if t.now < 0.15:
                MDAE_zero!
                t.id := 152
                t.cost := t.one2
                t.dp := (0.15 - t.now)*t.pps*0.6
                MDAE_judge!
            if t.now < 0.3 & {is_in_faction = no} & !idea(the_military):
                MDAE_zero!
                t.id := 153
                t.cost := t.one2
                t.dp := (0.3 - t.now)*t.pps*0.6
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
§POPB§            MDAE_judge!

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
TRY_CURRENCY=TRY_CURRENCY.replace('§POPB§',POPB)
# cheaper soldiers cost fighting strength (org, morale, attack abroad), so the mod only goes there while money is short
TRY_CURRENCY=TRY_CURRENCY.replace('#LOW',' t.lowmoney == 1 &' if P['lawl'] else '')
# tried and left alone: what the army pays its soldiers, the women law and the nuclear doctrine. A move that is switched off leaves nothing in the mod
if not P['offl']:TRY_CURRENCY=cut(TRY_CURRENCY,'        # expensive officer schools raise the wages of the whole army','        # volunteers earn more than drafted soldiers','').replace('        t.offl := §offl§\n','')
if not P['cons']:TRY_CURRENCY=cut(TRY_CURRENCY,'        # volunteers earn more than drafted soldiers','        # threatening others with nuclear weapons','').replace('        t.cons := §cons§\n','')
if not P['nukl']:TRY_CURRENCY=cut(TRY_CURRENCY,'        # threatening others with nuclear weapons','        # an army without women','').replace('        t.nukl := §nukl§\n','')
if not P['wom']:TRY_CURRENCY=cut(TRY_CURRENCY,'        # an army without women','        # socialist and green governments earn','').replace('    t.wom := §wom§\n','')
if not P['offl'] and not P['cons']:TRY_CURRENCY=cut(TRY_CURRENCY,'        # what the soldiers themselves cost per week','        # socialist and green governments earn' if not P['nukl'] and not P['wom'] else '        # ','')
if P['fxf']:
    # a weak currency costs up to twice the interest on the debt of the next years, not only on today's small debt
    def _c(a,b,n=1):
        global TRY_CURRENCY
        assert TRY_CURRENCY.count(a)==n,(TRY_CURRENCY.count(a),a);TRY_CURRENCY=TRY_CURRENCY.replace(a,b)
    _c("    if !idea(euro) & !flag(EU_joined_the_eurozone) & no(uses_own_reserve_currency) & !flag(MDAE_x_reserve):\n",'''    # where the debt is heading within some years
    t.x := max(t.bal*-1, 0)*§fxf§ + v.debt_pct
    t.y := clamp('''+_G+''', 0, §brkg§)*0.01*§fxf§ + 1
    t.x := max(t.x/t.y, v.debt_pct)
    t.ratef := (t.x - v.debt_pct)*0.1 + interest_rate
    t.debtf := t.x*0.01*t.gdp
    t.intf := t.debtf*0.00019*t.ratef*max(debt_fx_factor, 1)
    t.locked := 0
    if flag(MDAE_x_reserve):
        t.locked := 1
    if !idea(euro) & !flag(EU_joined_the_eurozone) & no(uses_own_reserve_currency) & any(t.locked == 0 | debt_fx_factor > 1.05 & t.service > §fxl§):
''')
    _c("        if !idea(japanese_yen):\n            MDAE_zero!\n","        if !idea(japanese_yen) & t.locked == 0:\n            MDAE_zero!\n")
    _c("        if !idea(bitcoin) & {date > 2009.1.2}:\n","        if !idea(bitcoin) & t.locked == 0 & {date > 2009.1.2}:\n")
    _c("max(interest_rate - ","max(t.ratef - ",3)
    _c("t.dm := debt_rate - debt*0.00019*","t.dm := t.intf - t.debtf*0.00019*",3)
if P['endk'] or P['hopl'] or P['endw']:
    _a='        t.gv := t.bg/t.speed*0.25 + 4\n';assert TRY_CURRENCY.count(_a)==1
    TRY_CURRENCY=TRY_CURRENCY.replace(_a,_a+'        if t.endv > 0 & t.gap > 0:\n            t.x := min(t.dm/t.gap, 1)\n            t.gv += t.x*t.endv\n')
if P['bailr']:
    # Millennium Dawn only shows its debt decisions to a player who pays more than 10% interest
    _a='    if t.soft < §bail§ & debt > 0.5 & treasury < 5 & ';assert TRY_CURRENCY.count(_a)==1
    if P['bailp']:   # the debt it pays back first lowers the interest a little
        TRY_CURRENCY=TRY_CURRENCY.replace(_a,'    t.y := treasury/t.gdp*-10.1 + interest_rate\n'+_a+'t.y > §bailr§ & !mission(debt_default_main_mission) & ')
    else:TRY_CURRENCY=TRY_CURRENCY.replace(_a,_a+'interest_rate > §bailr§ & !mission(debt_default_main_mission) & ')
if P['bailp']:
    # the IMF only helps a player whose treasury is nearly empty: big countries put their cash into the debt first
    _a='    if t.soft < §bail§ & debt > 0.5 & treasury < 5 & ';assert TRY_CURRENCY.count(_a)==1
    TRY_CURRENCY=TRY_CURRENCY.replace(_a,'    t.x := debt*§bailp§ + 5\n    if t.soft < §bail§ & debt > 0.5 & treasury < t.x & ')
if P['ask']:
    TRY_CURRENCY+='''
# How likely the country in scope says yes when it is asked to take over t.ask billions of debt: Millennium Dawn's own rules (its events bankruptcy.1 and
# bankruptcy.2). Also works out how much influence it would win (t.gain) and how much of it is still harmless (t.top)
MDAE_yes_chance:
    t.yes := 90
    t.no := 10
    if interest_rate >= 15:
        t.yes := 0
    elif interest_rate > 10:
        t.yes := 22.5
        t.no := 75
    elif interest_rate > 5:
        t.yes := 72
        t.no := 25
    if treasury < 0:
        t.yes *= 0.25
        if interest_rate > 8:
            t.yes := 0
    if potential_expense > potential_income:
        t.yes *= 0.15
    if t.ask > treasury:
        t.yes *= 0.1
        if {MDAE_new_version = yes}:
            t.yes := 0
    if t.ask > gdp_total:
        t.yes := 0
    t.chance := t.yes/(t.yes + t.no)
    t.x := mod.foreign_influence_modifier - t.shield + 1
    if {is_on_same_continent_as = ROOT}:
        t.x += mod.foreign_influence_home_continent_modifier
    else:
        t.x += mod.foreign_influence_continent_modifier
    t.gain := max(t.x, 0.2)*t.step
    # from 50% on a country can overthrow a government it does not like, from 81% on it can make a friendly one its puppet
    t.top := §asktop§
    t.past := 50
    if {has_government = ROOT}:
        t.top := 75
        t.past := 200

# Help from the two countries with the most influence here: the first takes over 20% of the debt, the second 15%. Asking costs 100 Political Power whatever
# the answer is, and the helper wins influence. So only in a deep crisis, only when a yes is likely, and only while its influence stays harmless
MDAE_try_friends:
    t.y := treasury/t.gdp*-10.1 + interest_rate
    t.x := debt*0.5 + 5
    if t.soft < §bail§ & debt > 0.5 & treasury < t.x & t.y > 10 & {is_subject = no} & !mission(debt_default_main_mission) & !decision(bankruptcy_seek_bailout_from_imf) & \\
      !decision(bankruptcy_seek_bailout_from_biggest_influencer) & !decision(bankruptcy_seek_bailout_from_second_biggest_influencer):
        t.shield := mod.foreign_influence_defense_modifier
        # shortly before the collapse every chance counts
        t.sure := §ask§
        if v.crash > 36:
            t.sure := §asklate§
'''+''.join(f'''        # Millennium Dawn only shows this decision when the number of that country in the game's list is not higher than the own one
        if influence_array[num] > {i} & influence_array[{i}] <= ROOT.id & !flag(MDAE_x_ask{i}):
            t.step := {st}
            t.ask := max(round(debt*{sh}), 1)
            t.chance := 0
            t.gain := 0
            var:influence_array^{i}:
                if {{exists = yes}} & {{is_ai = yes}} & !{{has_war_with = ROOT}}:
                    MDAE_yes_chance!
            t.x := influence_array_val[{i}] + t.gain
            if t.chance > t.sure & any(t.x < t.top | influence_array_val[{i}] > t.past):
                MDAE_zero!
                t.id := {191+i}
                t.cost := 100
                t.lump := min(t.ask, debt)*-1
                # no more interest on that part, and with less debt the rate falls for the rest as well
                t.dm := ((debt + t.lump)*t.lump/t.gdp*10 + t.lump*interest_rate)*-0.00019*max(debt_fx_factor, 1)
                t.gv := 0
'''+('' if not(P['endk'] or P['hopl'] or P['endw']) else '''                if t.endv > 0 & t.gap > 0:
                    t.x := min(t.dm/t.gap, 1)
                    t.gv := t.x*t.endv*t.chance
''')+'''                t.lump *= t.chance
                t.dm *= t.chance
                MDAE_judge!
''' for i,(st,sh) in enumerate(((15,0.2),(10,0.15))))
if P['fleew']:
    TRY_BIG+='''
# The last way out, shortly before the financial collapse: bankruptcy by its own choice. It leaves a quarter of the debt, and nobody loses popularity or an election over it
MDAE_try_last_resort:
§FLS§    if v.crash > §FLW§ & interest_rate >= 15 & {is_subject = no} & {has_war = no} & !mission(debt_default_main_mission):
        t.x := debt*0.5 + 5
        t.go := 0
        if treasury < t.x:
            # countries without international recognition have to fear no intervention, so they need not settle anything
            if no(is_full_state):
                t.go := 193
            elif debt > 3 & influence_array[num] > 1 & §DTOP§:
                t.go := 140
§SUBL§        if t.go > 0:
            MDAE_zero!
            t.id := t.go
            t.cost := §rcost§
            if t.go == 140:
                t.cost := 75
            t.gv := §fleev§
            MDAE_judge!
'''
if P['imfl']:TRY_BIG+='''
# A cheap loan from the IMF: for a year no interest has to be paid, however big the debt is. Whoever still spends more than it earns
# after that year loses a factory, some popularity and some stability, and goes on without interest.
MDAE_try_cheap_loan:
    t.x := debt_rate*t.k
    if t.x > §imfl§ & yes(MDAE_can_loan):
        MDAE_zero!
        t.id := 162
        t.cost := 50
§IMFV§        MDAE_judge!
'''.replace('§IMFV§','        t.gv := t.x*§imfv§\n' if P['imfm']==1 else '''        # a year of interest saved. Millennium Dawn gives 150 Political Power as soon as the budget is balanced again
        t.lump := debt_rate*-52
        if t.bal > -5:
            t.gv := §imfp§*v.pp_worth*t.one
''')
READ=READ.replace('§DPT§','' if not P['dptn'] else '    v.debt_pct := debt/t.gdp*100\n')
if P['dflt']:TRY_BIG+='''
# Bankruptcy, when the debt is hopeless (interest of 15% or more): only a quarter of the debt stays. Half of it has to be settled within
# a year, so this only happens when all three settlements can be paid on the same day. Then nobody gets a reason for war.
MDAE_try_default:
§FEWC§    if yes(MDAE_can_default):
        MDAE_zero!
        t.id := 140
        t.cost := §dcost§
        t.lump := debt*-0.75
        t.dm := (t.lump*interest_rate*-1 + debt*2)*0.00019*max(debt_fx_factor, 1)
        # a year of building three times as fast, but the economy falls into a depression
        t.gv := t.bg/t.speed*2*t.one - t.grow*0.04/t.cpg + 4 - 0.15*v.pp_worth
        MDAE_judge!
'''
TRY_BIG=TRY_BIG.replace('§FLW§','§fleew§' if not P['fls'] else 't.fls').replace('§FLS§','' if not P['fls'] else '''    # its 75 Political Power have to be there in time, so a country that earns little starts to save earlier
    t.fls := max(75 - political_power, 0)/max(political_power_daily*7, 1)
    t.fls := max(t.fls*-1 + §fleew§, §fls§)
''').replace('§LNL§','' if not P['lnl'] else '''        # Millennium Dawn gives no loan from 20% interest on, nor during a cheap loan from the IMF
        t.maxint := min(t.maxint, 20)
        if mission(cheap_loan_from_the_imf_mission):
            t.maxint := 0
''').replace('§SUBL§','' if not P['subl'] else '''            # a bankruptcy sets every subject free, and so does the collapse: a country that has any waits until the last moment
            if {num_subjects > 0} & v.crash < 50:
                t.go := 0
''').replace('§DTOP§','domestic_influence_amount > §dinf2§' if not P['dtop'] and not P['dtopl'] else 'any(domestic_influence_amount > §dinf2§ | {check_variable = { influence_array_val^0 < §dtop'+('' if P['dtop'] else 'l')+'§ }})').replace('§FEWC§','' if not P['dcsh'] else '    v.few_cash := debt*§dcsh§\n')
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
            t.v_off := (mod.offices_productivity*50 + 50)*t.pr
            t.gv := t.v_off*100/t.gdp*t.one*§slotv§
            if t.cash > §slotc§:
                MDAE_judge!
    # No slot to buy: help the productivity of the biggest state instead. The price follows the number of people who live
    # there, so this is for countries with few people.
    if t.low == 100 & t.lowmoney == 0 & population_total_m < §prodm§ & t.grow > 0:
        t.big := 0
        every_owned_state where {is_controlled_by = ROOT} & {automated_internal_investment_state_available = yes} & !sflag(encourage_productivity_in_state):
            if state_population_k > t.big:
                t.big := state_population_k
                t.slot := THIS.id
        if t.big > 0 & t.cash > §prodc§:
            MDAE_zero!
            t.id := 112
            t.cost := max(mod.internal_investments_pp_cost_modifier*75 + 75, 25)
            t.lump := max(t.big*0.09, 100)*0.00001*t.gdp*max(mod.internal_investments_money_cost_modifier + 1, 0.1)
            # 20% faster growth of productivity there, for 160 days
            t.gv := t.big*0.001/max(population_total_m, 0.01)*t.grow*0.088*t.one
            MDAE_judge!
'''
