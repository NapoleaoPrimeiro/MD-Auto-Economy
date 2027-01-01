"""Part B: buying, leasing, treasury, fuel, extras"""
from gen10a import *
W=lambda f,d:f'set_country_flag = {{ flag = {f} value = 1 days = {d} }}'
def LOG(x):return f'log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: {x}"'
NAMES={'bur':'bureaucracy','pol':'police','edu':'education','hea':'health','soc':'social','mil':'military'}
BUY='''
# Changes one budget law to the level wanted, for the price on Millennium Dawn's own list. As in the law window, levels in between can be skipped
MDAE_buy_law:
    temp automation_budget_next_level := v.goal_to
    MDAE_ask_law!
    if t.ok == 1:
        t.x := max(automation_law_cost_factor*t.price, 0)
        if political_power >= t.x:
            t.x *= -1
            add_political_power = mdt_x
            temp automation_budget_law := automation_budget_laws[t.j]
            meta_effect = { text = { add_ideas = [LAW] } LAW = "[?automation_budget_law.GetTokenKey]" }
            t.done := 1

# Newer Millennium Dawn versions phase tax changes in. Older ones do not know these two effects.
MDAE_tax_check_corporate:
    clamp_variable = { var = corporate_tax_rate min = 0 max = 50 }
    if hasvar(treasury_rate_with_interest):
        meta_effect = { text = { [T] = yes } T = "corporate_tax_transition_check" }

MDAE_tax_check_population:
    clamp_variable = { var = population_tax_rate min = 0 max = 50 }
    if hasvar(treasury_rate_with_interest):
        meta_effect = { text = { [T] = yes } T = "population_tax_transition_check" }

# Loan for mdt_loan billion, same 1% fee as the button
MDAE_borrow:
    temp take_debt_amount := max(t.loan, 0.01)
    temp take_debt_cost := take_debt_amount*1.01
    temp take_debt_min_gdp := 0
    take_manual_debt_effect!

# Buys the best move found
MDAE_buy:
    t.done := 0
    t.pay := t.best_cost*-1
    if v.goal < 70:
'''
first=True
for k,(c,var,cat,sel,arr,cf,n) in enumerate(LAWS):
    for up in(True,False):
        if c=='mil' and up:continue
        BUY+=f'''        {"if" if first else "elif"} v.goal == {ids(k,up)}:
            temp automation_budget_category := {cat}
            temp automation_budget_current_level := {var}
            temp automation_law_cost_factor := mod.{cf} + 1
            MDAE_buy_law!
            if t.done == 1:
                {W(f"MDAE_{'up' if up else 'dn'}_{c}",P['lockl'])}
{'' if not P['lockh'] else '                '+W(f"MDAE_hard_{c}",P['lockh'])+chr(10)}                {LOG(f"{'raised' if up else 'cut'} the {NAMES[c]} budget to level [?{var}|0]")}
''';first=False
def tax(i,who,word,step,flag):
    return f'''    elif v.goal == {i}:
        temp previous_tax_rate := {who}_tax_rate
        add_political_power = mdt_pay
        {who}_tax_rate += {step}
        MDAE_tax_check_{who}!
        {W(flag,P['lockt'])}
        t.done := 1
        {LOG(f"{word} tax now [?{who}_tax_rate|0]%")}
'''
BUY+=tax(71,'corporate','corporate',1,'MDAE_up_ctax')+tax(72,'corporate','corporate',-1,'MDAE_dn_ctax')+tax(73,'population','population',1,'MDAE_up_ptax')+tax(74,'population','population',-1,'MDAE_dn_ptax')
def step(names,back=False):
    L=list(zip(names,names[1:]))
    if back:L=[(b,a) for a,b in L][::-1]
    return ''.join(f'        {"if" if k==0 else "elif"} idea({a}):\n            add_ideas = {b}\n' for k,(a,b) in enumerate(L))
CARE=['fully_privatized_healthcare','partially_privatized_healthcare','partially_nationalized_healthcare','fully_nationalized_healthcare']
BUY+=f'''    elif v.goal == 81:
        # borrow what is missing for the step
        t.need := v.goal_lump + v.reserve*0.5
        if treasury < t.need:
            t.loan := (t.need - treasury)*1.01 + 0.01
            MDAE_borrow!
        if treasury > v.goal_lump:
            add_political_power = mdt_pay
            treasury -= econ_cycle_upg_cost
            increase_economic_growth!
            t.done := 1
            {LOG("moved the economic cycle up one step for [?econ_cycle_upg_cost|2]b")}
    elif v.goal == 75:
        MDAE_leave_un_esco!
        t.done := 1
        {LOG("left the research program of the United Nations")}
    elif v.goal == 76:
        MDAE_leave_un_ido!
        t.done := 1
        {LOG("left the industry program of the United Nations")}
    elif v.goal == 77:
        MDAE_leave_un_cdf!
        t.done := 1
        {LOG("left the development fund of the United Nations")}
    elif v.goal == 82:
        add_political_power = mdt_pay
        decrease_corruption!
        t.done := 1
        {LOG("lowered corruption one level")}
    elif v.goal == 83:
        add_political_power = mdt_pay
{step(TRADE)}        {W('MDAE_x_trade',30)}
        t.done := 1
        {LOG("opened the trade law one step")}
    elif v.goal == 113:
        add_political_power = mdt_pay
{step(TRADE[1:],True)}        {W('MDAE_x_trade',30)}
        {W('MDAE_oil_home',1500)}
        t.done := 1
        {LOG("closed the trade law one step to keep more oil")}
    elif v.goal == 84:
        add_political_power = mdt_pay
{step(REGS)}        {W('MDAE_x_regs',500)}
        t.done := 1
        {LOG("loosened the employment law one step")}
    elif v.goal == 85:
        add_political_power = mdt_pay
{step(REGS,True)}        {W('MDAE_x_regs',500)}
        t.done := 1
        {LOG("tightened the employment law one step")}
    elif v.goal == 86:
        add_political_power = mdt_pay
{step(MINING)}        {W('MDAE_x_mining',30)}
        t.done := 1
        {LOG("loosened the mining law one step")}
    elif v.goal == 87:
        add_political_power = mdt_pay
        add_ideas = minimal_maintenance
        {W('MDAE_x_maint',900)}
        t.done := 1
        {LOG("switched to minimal maintenance")}
    elif v.goal == 88:
        add_political_power = mdt_pay
        add_ideas = standard_maintenance
        {W('MDAE_x_maint',900)}
        t.done := 1
        {LOG("switched to standard maintenance")}
    elif v.goal == 89:
        add_political_power = mdt_pay
{step(CARE,True)}        {W('MDAE_x_care',900)}
        t.done := 1
        {LOG("made healthcare one step more private")}
    elif v.goal == 90:
        # the real price is 75, times the cost factor; the other 40 only counted in the comparison
        t.pay += 40
        add_political_power = mdt_pay
{step(CARE)}        {W('MDAE_x_care',900)}
        t.done := 1
        {LOG("made healthcare one step more public")}
    elif v.goal == 91:
        temp treasury_change := display_income*2
        # printing works once a month, so it counts as income of its own
        v.print_inc += treasury_change*0.03
        modify_treasury_effect!
        add_political_power = -50
        printing_money_var += 1
        if idea(gold_standard_back):
            set_country_flag = {{ flag = printed_money_recently value = 1 days = 90 }}
        elif idea(silver_standard):
            set_country_flag = {{ flag = printed_money_recently value = 1 days = 60 }}
        elif idea(bi_metal_standard):
            set_country_flag = {{ flag = printed_money_recently value = 1 days = 45 }}
        else:
            set_country_flag = {{ flag = printed_money_recently value = 1 days = 30 }}
        print_money_inflation_pressure += 0.004
        if !{{is_in_array = {{ global.printing_money_nations = THIS.id }}}}:
            add_to_array = {{ global.printing_money_nations = THIS.id }}
        t.done := 1
        {LOG("printed [?treasury_change|2]b")}
    elif v.goal == 92:
        add_political_power = -25
        cb_policy_rate -= 1
        clamp_variable = {{ var = cb_policy_rate min = 0 max = 30 }}
        {W('temp_cb_rate_changed',30)}
        {W('MDAE_dn_cb',180)}
        t.done := 1
        {LOG("central bank rate now [?cb_policy_rate|0]%")}
    elif v.goal == 93:
        add_political_power = -25
        cb_policy_rate += 1
        clamp_variable = {{ var = cb_policy_rate min = 0 max = 30 }}
        {W('temp_cb_rate_changed',30)}
        {W('MDAE_up_cb',180)}
        t.done := 1
        {LOG("central bank rate now [?cb_policy_rate|0]%")}
    elif v.goal == 98:
        add_political_power = -75
        protest_strength -= 20
        clamp_variable = {{ var = protest_strength min = 0 max = 100 }}
        add_stability = 0.02
        {W('MDAE_x_reform',365)}
        t.done := 1
        {LOG("made a reform to calm the protests, strength now [?protest_strength|0]")}
    elif v.goal == 163:
        # takes the Political Power itself
        meta_effect = {{ text = {{ [T] = yes }} T = "MD_protests_bribe_effect" }}
        {W('MDAE_x_bribe',90)}
        t.done := 1
        {LOG("paid the leaders of the protests, strength now [?protest_strength|0]")}
    elif v.goal == 164:
        # takes the Political Power itself
        meta_effect = {{ text = {{ [T] = yes }} T = "MD_protests_give_promises_effect" }}
        {W('MDAE_x_promise',60)}
        t.done := 1
        {LOG("made promises to calm the protests, strength now [?protest_strength|0]")}
    elif v.goal == 165:
        # takes the Political Power itself
        meta_effect = {{ text = {{ [T] = yes }} T = "MD_protests_delve_demands_effect" }}
        {W('MDAE_x_demand',60)}
        t.done := 1
        {LOG("met a demand of the protesters, strength now [?protest_strength|0]")}
    elif v.goal == 101:
        add_political_power = -75
        temp treasury_change := -3
        modify_treasury_effect!
        set_country_flag = MD_tax_relief_active
        MD_tax_relief_target_stability := clamp(stability + 0.05, 0, 1)
        add_timed_idea = {{ idea = MD_tax_relief_promise_idea days = 300 }}
        activate_mission = MD_tax_relief_mission
        {W('MDAE_x_relief',500)}
        t.done := 1
        {LOG("promised tax relief to calm the protests")}
    elif v.goal == 102:
        add_political_power = -75
        temp treasury_change := -3
        modify_treasury_effect!
        set_country_flag = MD_jobs_program_active
        MD_jobs_target_unemployment := max(total_unemployed_percentage_display - 0.015, 0)
        add_timed_idea = {{ idea = MD_jobs_for_unemployed_idea days = 350 }}
        activate_mission = MD_jobs_program_mission
        {W('MDAE_x_jobs',500)}
        t.done := 1
        {LOG("started a jobs program to calm the protests")}
    elif v.goal == 99:
        add_political_power = -100
        add_days_mission_timeout = {{ mission = MD_incoming_revolt days = 280 }}
        v.revolt_left += 9
        {W('MDAE_x_appease',700)}
        t.done := 1
        {LOG("appeased the rebels, 280 more days to calm the country")}
    elif v.goal == 103:
        add_political_power = mdt_pay
        if any({{has_government = nationalist}} | {{has_government = fascism}} | net_immigration_rate > 0):
            add_ideas = slightly_regulated_immigration
        else:
            add_ideas = open_borders
        {W('MDAE_x_border',700)}
        t.done := 1
        {LOG("loosened the border law to level [?migration_law|0]")}
    elif v.goal == 151:
        add_political_power = mdt_pay
        add_ideas = no_women_in_military
        {W('MDAE_x_women',900)}
        t.done := 1
        {LOG("no women in the military any more, for more stability")}
    elif v.goal > 151 & v.goal < 154:
        add_political_power = mdt_pay
        if v.goal == 152:
            add_ideas = intervention_local_security
        else:
            add_ideas = intervention_isolation
        {W('MDAE_x_interv',900)}
        t.done := 1
        {LOG("a more peaceful foreign intervention law, for more Political Power")}
    elif v.goal == 154:
        add_political_power = mdt_pay
        add_ideas = officer_baptism_by_fire
        {W('MDAE_x_officer',900)}
        t.done := 1
        {LOG("a cheaper officer training law, for lower wages in the army")}
    elif v.goal > 154 & v.goal < 157:
        add_political_power = mdt_pay
        if v.goal == 155:
            add_ideas = partial_draft_army
        else:
            add_ideas = draft_army
        {W('MDAE_x_draft',900)}
        t.done := 1
        {LOG("a cheaper conscription law, for lower wages in the army")}
    elif v.goal == 157:
        add_political_power = mdt_pay
        swap_ideas = {{ remove_idea = nuclear_power_off add_idea = nuclear_power_def }}
        {W('MDAE_x_nuke',900)}
        t.done := 1
        {LOG("a defensive nuclear doctrine, for more stability")}
    elif v.goal > 103 & v.goal < 107:
        add_political_power = mdt_pay
        if v.goal == 104:
            add_ideas = gold_standard_back
        elif v.goal == 105:
            add_ideas = silver_standard
        else:
            add_ideas = bi_metal_standard
        {W('MDAE_x_backing',900)}
        t.done := 1
        {LOG("changed what backs the currency")}
    elif v.goal > 106 & v.goal < 110:
        add_political_power = mdt_pay
        if v.goal == 107:
            add_ideas = japanese_yen
        elif v.goal == 108:
            add_ideas = bitcoin
        else:
            add_ideas = no_foreign_reserve
        {W('MDAE_x_reserve',900)}
        t.done := 1
        {LOG("changed the reserve currency")}
    elif v.goal == 160:
        MDAE_sign_treaty!
        t.done := 1
    elif v.goal == 161:
        MDAE_sign_trade!
        t.done := 1
    elif v.goal == 111:
        debt_bailout := 0
§PURSE§        activate_decision = bankruptcy_seek_bailout_from_imf
        # only pay when the request really went out
        if debt_bailout > 0:
            add_political_power = -50
            t.done := 1
            {LOG("asked the IMF for a bailout of [?debt_bailout|0]b")}
        {W('MDAE_x_bailout',370)}
§LOAN§§ASK§    elif v.goal == 140:
§CASH§        v.old_debt := debt
        MDAE_default!
        {W('MDAE_x_default',410)}
        t.done := 1
        {LOG("went bankrupt with [?MDAE_old_debt|0]b of debt and settled it the same day, [?debt|0]b left")}
    elif v.goal == 94:
        # Millennium Dawn's own function checks and charges the Political Power and the money
        t.keep := automation_pp_reserve
        automation_pp_reserve := 0
        temp automation_internal_investment_attempt := 1
        temp automation_internal_investment_started := 0
        var:mdt_slot:
            internal_investment_apply_expand_building_capacity!
        automation_pp_reserve := t.keep
        if automation_internal_investment_started == 1:
            t.done := 1
            v.free += 1
            var:mdt_slot:
                log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: bought a building slot in [THIS.GetName]"
    elif v.goal == 112:
        t.keep := automation_pp_reserve
        automation_pp_reserve := 0
        temp automation_internal_investment_attempt := 1
        temp automation_internal_investment_started := 0
        var:mdt_slot:
            internal_investment_apply_encourage_productivity!
        automation_pp_reserve := t.keep
        if automation_internal_investment_started == 1:
            t.done := 1
            var:mdt_slot:
                log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: helped the productivity of [THIS.GetName]"
    ingame_update_setup!
    if t.done == 1:
        v.last_action := v.goal
        v.moves += 1
§ONE1§    else:
        # it was refused: leave it alone for up to half a year, however many others are refused as well
        add_to_array = {{ MDAE_refused = MDAE_goal }}
        if v.ban_week == 0:
            v.ban_week := v.week + 26
        {LOG("could not do move [?MDAE_goal|0], trying others")}
'''
for _k,_a,_b in(('wom','    elif v.goal == 151:\n','    elif v.goal > 151 & v.goal < 154:\n'),('offl','    elif v.goal == 154:\n','    elif v.goal > 154 & v.goal < 157:\n'),('cons','    elif v.goal > 154 & v.goal < 157:\n','    elif v.goal == 157:\n'),('nukl','    elif v.goal == 157:\n','    elif v.goal > 103 & v.goal < 107:\n')):
    if not P[_k]:BUY=cut(BUY,_a,_b,'')
BUY=BUY.replace('§PURSE§        activate_decision = bankruptcy_seek_bailout_from_imf\n','        activate_decision = bankruptcy_seek_bailout_from_imf\n' if not P['bailp'] else '''        # the IMF only helps when the treasury is nearly empty: the cash pays back debt first
        if treasury > 4:
            temp repay_debt_max := 0
            temp repay_debt_amount := treasury - 4
            repay_manual_debt_effect!
        if treasury < 5'''+(' & interest_rate > §bailr§' if P['bailr'] else '')+''':
            activate_decision = bankruptcy_seek_bailout_from_imf
''')
_cash='''        # Millennium Dawn only helps whose treasury is nearly empty: the cash pays back debt first
        if treasury > 4:
            temp repay_debt_max := 0
            temp repay_debt_amount := treasury - 4
            repay_manual_debt_effect!
'''
if P['fleew']:   # after paying back with the cash the interest may be too low for a bankruptcy
    _a=BUY[BUY.index('        MDAE_default!\n'):];_a=_a[:_a.index('    elif v.goal == 94:')]
    BUY=BUY.replace(_a,'        if treasury < 5 & interest_rate >= 15:\n'+''.join('    '+x+'\n' for x in _a.rstrip('\n').split('\n')))
BUY=BUY.replace('§CASH§',_cash if P['fleew'] else '').replace('§ASK§',('' if not P['ask'] else '''    elif v.goal > 190 & v.goal < 193:
        debt_bailout := 0
'''+_cash+'''        # the decision takes its 100 Political Power by itself
        if treasury < 5 & interest_rate > 10:
            if v.goal < 192:
                activate_decision = bankruptcy_seek_bailout_from_biggest_influencer
            else:
                activate_decision = bankruptcy_seek_bailout_from_second_biggest_influencer
        if debt_bailout > 0:
            t.done := 1
            {LOG("asked an influential country to take over [?debt_bailout|0]b of debt")}
        if v.goal < 192:
            {W('MDAE_x_ask0',370)}
        else:
            {W('MDAE_x_ask1',370)}
'''.replace('{LOG("asked an influential country to take over [?debt_bailout|0]b of debt")}',LOG("asked an influential country to take over [?debt_bailout|0]b of debt")).replace("{W('MDAE_x_ask0',370)}",W('MDAE_x_ask0',370)).replace("{W('MDAE_x_ask1',370)}",W('MDAE_x_ask1',370)))+('' if not P['fleew'] else '''    elif v.goal == 193:
'''+_cash+'''        v.old_debt := debt
        if treasury < 5 & interest_rate >= 15:
            MDAE_default_only!
            t.done := 1
            '''+LOG("stopped paying its debt of [?MDAE_old_debt|0]b just before the financial collapse, [?debt|0]b left")+'''
'''))
BUY=BUY.replace('§LOAN§','' if not P['imfl'] else '''    elif v.goal == 162:
        activate_decision = bankruptcy_cheap_loans_from_imf
        # only pay when the loan really came
        if mission(cheap_loan_from_the_imf_mission):
            add_political_power = -50
            t.done := 1
            {LOG("took a cheap loan from the IMF: no interest on [?debt|0]b of debt for a year")}
        {W('MDAE_x_loan',370)}
'''.replace('{LOG("took a cheap loan from the IMF: no interest on [?debt|0]b of debt for a year")}',LOG("took a cheap loan from the IMF: no interest on [?debt|0]b of debt for a year")).replace("{W('MDAE_x_loan',370)}",W('MDAE_x_loan',370)))
POLICY='''
# Prices every possible move, buys the best one, repeats until it has to save Political Power
MDAE_policy:
    if v.ban_week > 0 & v.week > v.ban_week:
        clear_array = MDAE_refused
        v.ban_week := 0
'''+('' if not P['fpause'] else '''    # a country with hardly any Political Power must not spend it on national focuses while its debt runs away: the panel then asks to wait with the next one
    MDAE_read!
    if any(t.brake > §fpaub§ | mission(bankruptcy_incoming_collapse)) & political_power_daily < §fpause§ & political_power < 150:
        '''+W('MDAE_pp_first',10)+'''
''')+'''    t.loops := 0
    t.stop := 0
    while t.loops < 8 & t.stop == 0:
        t.loops += 1
        MDAE_read!
        t.best := §thr§
        if political_power > 400:
            t.best := 0.01
        t.best_cost := 0
'''+('        t.best_dmp := 0\n' if P['endn'] else '')+'''        v.goal := 0
        v.goal_lump := 0
        if !flag(MDAE_no_laws):
            MDAE_try_big!
        MDAE_try_calm!
        if !flag(MDAE_no_laws):
            MDAE_try_laws!
            MDAE_try_other_laws!
            MDAE_try_currency!
        if !flag(MDAE_no_taxes):
            MDAE_try_taxes!
        if !flag(MDAE_no_tricks):
            MDAE_try_money_tricks!
            MDAE_try_bailout!
'''+('            MDAE_try_friends!\n' if P['ask'] else '')+('            MDAE_try_last_resort!\n' if P['fleew'] else '')+('' if not P['imfl'] else '            if t.grw == 1:\n                MDAE_try_cheap_loan!\n' if P['dual'] and P['imfm']==1 else '            MDAE_try_cheap_loan!\n')+('' if not P['dflt'] else ('            if t.grw == 0:\n                MDAE_try_default!\n' if P['gdfl']>8 else '            if any(t.grw == 0 | t.service > §gdfl§):\n                MDAE_try_default!\n') if P['dual'] else '            MDAE_try_default!\n')+('''        if !flag(MDAE_no_foreign):
            MDAE_try_un!
'''+('            MDAE_try_partner!\n' if P['trt'] else '')+'''''' if P['un'] else '')+'''        if !flag(MDAE_no_build)'''+(' & !mission(cheap_loan_from_the_imf_mission)' if P['imfl'] else '')+''':
            MDAE_try_slot!
'''+('        MDAE_try_end!\n' if P['endn'] and not P['odr'] else '')+'''        v.goal_cost := t.best_cost
        if v.goal == 0:
            t.stop := 1
            v.pp_worth *= 0.7
        else:
            if t.loops == 1:
                v.pp_worth := min(t.best*0.2 + v.pp_worth*0.8, §ppcap§)
            t.need := t.best_cost + v.keep_pp + t.hold'''+(' + t.endh' if P['endn'] else '')+'''
§FREE§§ENDK§            if political_power >= t.need:
                MDAE_buy!
            else:
                t.stop := 1
'''
LEASE=f'''
# Leased civilian factories cost no Political Power, but each one is dearer than the last
MDAE_lease:
    t.loops := 0
    t.stop := 0
    t.ncf0 := num_of_civilian_factories
    t.moved := 0
    while t.loops < 4 & t.stop == 0:
        t.loops += 1
        t.stop := 1
        MDAE_read!
        # one more factory must not change what money is worth, or the mod leases it and gives it back again and again
        t.lam0 := t.lamavg
        t.lsave := -999
        t.step := (mod.inflation_cost_multiplier_modifier + 1)*0.1 + gdp_per_capita*0.001
§LSI§        # it only builds: factories outside your states are not part of the GDP and bring no taxes
        t.gain := (1 - t.cg)*t.cw
        # the game takes whole factories for consumer goods: with only a few of them, count what is really left
        t.more := t.gain
        if t.fac < §tfew§ & t.civs < §runciv§:
            t.x := max(round((t.fac + 1)*t.cg - 0.499), 0)
            t.more := (t.goods + 1 - t.x)*t.cw
            t.x := max(round((t.fac - 1)*t.cg - 0.499), 0)
            t.gain := (t.x + 1 - t.goods)*t.cw
        t.next := (leased_factories + 1)*t.step*t.k
        t.last := leased_factories*t.step*t.k
        t.x := t.soft - t.next*0.5
        MDAE_money_worth!
        t.left := t.soft - t.next
        t.bar := t.next*t.lam*§lbar§
        # with few factories that build there is hardly any growth, so the first leased ones may cause a deficit
        t.deep := §lnorm§
        if t.civs < §lciv§:
            t.deep := §lfl§
        if t.civs < 1:
            t.bar := t.next*§lone§
        # savings are there to be used: while they can pay for it long enough, only the worth of the factory counts
        t.can := 0
        if t.left > t.deep:
            t.can := 1
        t.burn := t.next - t.bal
        if t.civs < §runciv§ & t.cash > 0 & t.cash > t.burn:
            t.can := 1
            t.bar := min(t.bar, t.next*§runbar§)
        if leased_factories < 20 & rented_civilian_factories < 1 & t.more > t.bar & t.can == 1 & t.years > 2.5 & treasury > v.reserve & !flag(MDAE_lease_wait){' & !flag(MDAE_dry)' if P.get('dryl') else ''}:
            if !flag(lease_civilian_factories_flag):
                set_country_flag = lease_civilian_factories_flag
            add_offsite_building = {{ type = industrial_complex level = 1 }}
            leased_civilian_factories += 1
            leased_factories += 1
            lease_factories_cumulative_cost += leased_factories
            v.leased += 1
            t.moved += 1
            ingame_update_setup!
            t.stop := 0
            {LOG("leased a civilian factory, now [?leased_factories|0]")}
        elif v.leased > 0 & leased_civilian_factories > 0:
            # give one back when it costs more than it is worth
            t.x := t.last*0.5 + t.soft
            MDAE_money_worth!
            t.bar := t.last*t.lam*§lback§
            if t.civs < 2 & t.soft > §lfl2§:
                t.bar := min(t.bar, t.last*§lone§*0.6)
            t.burn := t.bal*-0.4
            if t.civs < §runciv1§ & t.cash > 0 & t.cash > t.burn:
                t.bar := min(t.bar, t.last*§runbar1§)
            if any(t.gain < t.bar | t.years < 1):
                MDAE_unlease!
                t.moved -= 1
                t.stop := 0
                # the budget may swing from week to week, for example while fuel runs out: no new lease for two months
                {W('MDAE_lease_wait',60)}
                {LOG("gave a leased factory back, now [?leased_factories|0]")}

MDAE_unlease:
    if leased_civilian_factories == 1:
        clr_country_flag = lease_civilian_factories_flag
    add_offsite_building = {{ type = industrial_complex level = -1 }}
    lease_factories_cumulative_cost -= leased_factories
    leased_civilian_factories += -1
    leased_factories += -1
    v.leased += -1
    ingame_update_setup!
'''
# the borrowing limit follows from the interest rate: leased factories may use all of it
if P['ctl']:
    _a='''        t.deep := §lnorm§
        if t.civs < §lciv§:
            t.deep := §lfl§
''';assert LEASE.count(_a)==1
    LEASE=LEASE.replace(_a,'''        t.deep := t.floor
        if t.civs < §lciv§:
            t.deep := min(t.floor, §lfl§)
''')
if P['infcap'] and not P['ctl']:
    _a='''        t.deep := §lnorm§
        if t.civs < §lciv§:
            t.deep := §lfl§
''';assert LEASE.count(_a)==1
    LEASE=LEASE.replace(_a,'''        t.deep := t.cool*§lnorm§
        if t.civs < §lciv§:
            t.deep := t.cool*§lfl§
''')
if P['lz']:
    _a='''        if leased_factories < 20 & rented_civilian_factories < 1 & t.more > t.bar & t.can == 1 & t.years > 2.5 & treasury > v.reserve & !flag(MDAE_lease_wait)''';assert LEASE.count(_a)==1
    LEASE=LEASE.replace(_a,'''        # a country without a factory that builds stays poor for ever while its people have no work: the first ones are leased on credit
        t.must := 0
        if t.civs < §lz§ & leased_factories < §lzn§ & total_unemployed_percentage_display > §lzu§ & t.more >= 0 & !mission(bankruptcy_incoming_collapse):
            t.must := 1
        if leased_factories < 20 & rented_civilian_factories < 1 & any(t.must == 1 | {AND = { check_variable = { mdt_more > mdt_bar } check_variable = { mdt_can = 1 } check_variable = { treasury > MDAE_reserve } }}) & t.years > 2.5 & !flag(MDAE_lease_wait)''')
    _a='''            if any(t.gain < t.bar | t.years < 1):
''';assert LEASE.count(_a)==1
    LEASE=LEASE.replace(_a,'''            # a country that hardly builds without them keeps them
            if t.civs < '''+f'{P["lz"]+P["lzk"]:g}'+''' & total_unemployed_percentage_display > §lzu§ & leased_factories <= §lzn§:
                t.bar := 0
            if any(t.gain < t.bar | t.years < 1):
''')
LEASE=LEASE.replace('§LSI§','' if not P['lsi'] else '''        # Millennium Dawn multiplies all additional expenses with the inflation once more
        t.step *= mod.inflation_cost_multiplier_modifier + 1
''')
LEASE=dual(LEASE)
if P.get('plan'):LEASE=LEASE.replace("MDAE_lease:\n    t.loops := 0\n    t.stop := 0\n","""MDAE_lease:
    t.loops := 0
    t.stop := 1
    if g.year < 2008 & leased_factories < §plan§:
        if !flag(lease_civilian_factories_flag):
            set_country_flag = lease_civilian_factories_flag
        add_offsite_building = { type = industrial_complex level = 1 }
        leased_civilian_factories += 1
        leased_factories += 1
        lease_factories_cumulative_cost += leased_factories
        v.leased += 1
        ingame_update_setup!
    if g.year > 2007 & leased_factories > 0:
        MDAE_unlease!
""")
TREASURY=f'''
# Never lets the treasury run dry (the forced loan is expensive) and repays debt with idle cash
MDAE_treasury:
    MDAE_read!
    t.two := treasury_rate*2 + treasury
    if t.two < 0 & interest_rate < 20 & !mission(cheap_loan_from_the_imf_mission):
        t.loan := max(treasury_rate*-6, 0) - treasury + v.reserve*0.2
        MDAE_borrow!
        {LOG("borrowed [?take_debt_amount|2]b before the treasury ran out")}
    elif debt > 0 & !mission(cheap_loan_from_the_imf_mission) & !flag(paused_debt_repayment):
        # keep the price of the move it is saving for, if the Political Power is nearly there
        t.keepcash := v.reserve
        t.pp90 := political_power_daily*90 + political_power
        if v.goal_lump > 0 & t.pp90 > v.goal_cost:
            t.keepcash += v.goal_lump
'''+('' if not P['kpc'] else '''        # with a deficit, what was just borrowed is not paid back a week later: every loan costs 1%
        t.x := treasury_rate*-6 + v.reserve*0.2
        t.keepcash := max(t.keepcash, t.x)
''')+f'''        t.spare := treasury - t.keepcash
        t.minpay := max(t.gdp*0.002, 0.01)
        if t.spare > t.minpay:
            temp repay_debt_max := 0
            temp repay_debt_amount := t.spare
            repay_manual_debt_effect!
'''
REACTOR=f'''
# Nuclear plants stand still once their reactor fuel is used up, and most countries can't make it themselves.
# Millennium Dawn sells it with the diplomatic action purchase_reactor_grade_material: 5000 kg for 4 billion and
# 25 Political Power, once every 90 days from each seller.
MDAE_reactor_fuel:
    t.hold := 0
    v.reactor_lost := 0
    v.reactor_left := 999
    if nuclear_reactors > 0 & nuclear_fuel_consumption > 0.01 & !flag(disable_nuclear_power_plant_flag) & !idea(non_nuclear_power):
        t.use := nuclear_fuel_consumption - total_nuclear_reactor_fuel_production
        # own enrichment plants that are switched off
        if t.use > 0 & undamaged_enrichment_facilities > 0 & !flag(enabled_nuclear_reactor_fuel_production):
            set_country_flag = enabled_nuclear_reactor_fuel_production
        if t.use > 0.01:
            v.reactor_left := min(var_reactor_material_stockpile/t.use, 999)
            if v.reactor_left < §nplan§ & !flag(MDAE_no_trade):
                t.found := 0
                # 4 billion is too much for a tiny economy
                if gdp_total > 16 & !mission(bankruptcy_incoming_collapse) & no(MD_special_countries):
                    MDAE_find_seller!
                t.need := v.keep_pp + 25
                if t.found == 0:
                    # nobody sells: other plants have to be ready when the reactors stop
                    v.reactor_lost := 0.01
                    if var_reactor_material_stockpile > 0:
                        v.reactor_lost := nuclear_energy_generation*t.use/nuclear_fuel_consumption
                elif v.reactor_left < §nbuy§:
                    if political_power < t.need:
                        # save for it
                        t.hold := 25
                    else:
                        t.loan := v.reserve*0.5 + 4 - treasury
                        if t.loan > 0 & v.reactor_left < §nloan§ & interest_rate < 20 & !mission(cheap_loan_from_the_imf_mission):
                            MDAE_borrow!
                        if treasury > 4:
                            MDAE_reactor_deal!
                            v.last_action := 114
'''
# the game wants a written number here, not a variable
IMPORT=''.join(f'''                        {"if" if n==1 else "elif"} t.lots == {n}:
                            create_import = {{ resource = oil amount = {8*n} exporter = PREV }}
''' for n in range(1,25))
FUEL=f'''
# Fossil power plants burn fuel. The market sells 100k fuel for 0.1b every four weeks, which is far cheaper
# than the civilian factory that pays for 8 imported oil. So it buys there first and imports only the rest.
MDAE_fuel:
§STOPF§    # did the oil that was ordered last week arrive?
    if v.oil_asked > 0:
        t.got := max(resource_imported@oil - v.oil_was, 0)
        t.x := v.oil_asked*0.6
        if t.got < t.x:
            if t.got < 1 & !flag(MDAE_import_ok) & !flag(MDAE_import_other):
                # not even a drop, and no order ever worked: ask the same seller once more with the other form of the command
                set_country_flag = MDAE_import_other
            else:
                var:MDAE_oil_seller:
                    set_country_flag = {{ flag = MDAE_sold_out_@ROOT value = 1 days = 240 }}
                if !flag(MDAE_import_ok):
                    clr_country_flag = MDAE_import_other
            v.imports -= round((v.oil_asked - t.got)/8)
            if hasvar(MDAE_fuel_made):
                v.fuel_made -= max(mod.fuel_gain_factor + 1, 0.1)*2.69*(v.oil_asked - t.got)
        if t.got >= 1:
            set_country_flag = MDAE_import_ok
        v.oil_asked := 0
    t.was := v.fuel_last
    t.trend := fuel_k - v.fuel_last
    v.fuel_last := fuel_k
    if v.fuel_new > 0:
        # it bought 100k last week, which hides how much is burned
        v.fuel_new := 0
        t.trend -= 100
    # fuel burned per hour; this drops to nothing while the tanks are empty, so remember the highest
    t.burn := powerplants_and_pop_fuel_consumption*-1
    v.fuel_use := max(v.fuel_use*0.98, t.burn)
    # what the country makes per week, read from the tank; weeks in which its use changed do not count
    t.flat := max(t.burn - v.fuel_burn, v.fuel_burn - t.burn) - v.fuel_use*0.03
    if t.was < 1:
        # empty tank at the start of the week: nothing was burned, so the rise is all that was made
        if any(fuel_ratio < 0.99 | v.fuel_made < t.trend):
            v.fuel_made := t.trend
    elif fuel_k > 1 & fuel_ratio < 0.99 & v.week > 1 & t.flat < 0:
        v.fuel_made := t.trend + t.burn*0.168
    v.fuel_burn := t.burn
    # an empty tank cannot fall any further: in a blackout, compare what is made with what is needed
    if any(t.was < 1 | fuel_k < 1) & hasvar(MDAE_fuel_made):
        t.trend := v.fuel_made - v.fuel_use*0.168
    v.fuel_trend := t.trend
    t.small := 0
    if v.week > 8:
        if t.was < 1 & fuel_ratio > 0.9:
            # empty a week ago and full again now: these tanks are too small to bridge the gaps
            t.small := 1
    t.buy := 0
    if fuel_ratio < 0.1:
        t.buy := 1
    # 1.3b a year is nothing for a big economy, and saves the factory that would pay for the same oil
    if fuel_ratio < 0.9 & t.trend < -1 & gdp_total > §fbig§:
        t.buy := 1
    if fuel_ratio < 0.45 & t.trend < -1 & v.week > §wk0§:
        t.weeks := fuel_k/(t.trend*-1)
        if t.weeks < §fbuy§:
            t.buy := 1
        # the market brings 25k a week
        t.short := t.trend*-1 - 25
        if t.short > 1:
            t.weeks := fuel_k/t.short
            if t.weeks < §fimp§ & !flag(MDAE_no_trade):
                MDAE_import_oil!
    if t.buy == 1 & !flag(MDAE_no_trade) & !flag(recently_bought_fuel) & !mission(energy_automatic_fuel_purchase) & !mission(bankruptcy_incoming_collapse) & treasury > 0.15:
        buy_fuel_from_the_market_effect!
        {W('recently_bought_fuel',28)}
        v.fuel_new := 1
        {LOG("bought 100k fuel from the market")}

# Orders the missing oil from one country. The game shows how much a law sets aside for export, but not how much of that
# is still free. So it asks the biggest seller, looks a week later at what arrived, and then asks the next one for the rest.
MDAE_import_oil:
    # one lot is 8 oil and takes one civilian factory
    t.lots := round(t.short*§oilmore§/max(mod.fuel_gain_factor + 1, 0.1) + 0.4)
    t.lots := min(t.lots, round(v.civs_free*§oilshare§))
    t.lots := min(t.lots, 24)
    if t.lots >= 1:
        t.most := 8
        t.found := 0
        every_other_country where !{{has_war_with = ROOT}} & resource_produced@oil > 8 & !flag(MDAE_sold_out_@ROOT):
            t.room := resource_produced@oil*mod.min_export
            if t.room > 8:
                # oil from next door needs no ships
                if {{is_neighbor_of = ROOT}}:
                    t.room *= 3
            if t.room > t.most:
                t.most := t.room
                t.seller := THIS.id
                t.found := 1
        if t.found == 0:
            # the world is sold out and the tanks are emptying: from now on the country has to live with its own oil
            {W('MDAE_dry',400)}
        else:
            t.amount := t.lots*8
            v.oil_was := resource_imported@oil
            v.oil_asked := t.amount
            v.oil_seller := t.seller
            if flag(MDAE_import_other):
                var:mdt_seller:
                    ROOT:
{IMPORT}            else:
                # the amount and the seller's tag are written into the command, as Millennium Dawn does it in its own scripts
                meta_effect = {{ text = {{ create_import = {{ resource = oil amount = [LOTS] exporter = [SELLER] }} }} LOTS = "[?mdt_amount|.0]" SELLER = "[?MDAE_oil_seller.GetTag]" }}
            var:mdt_seller:
                log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: importing [?mdt_amount|0] more oil from [THIS.GetName]"
            v.imports += t.lots
            v.civs_free -= t.lots
            if hasvar(MDAE_fuel_made):
                v.fuel_made += max(mod.fuel_gain_factor + 1, 0.1)*2.69*t.amount
'''
if P['autofuel']:
    _a='    # fuel burned per hour; this drops to nothing while the tanks are empty, so remember the highest\n';assert FUEL.count(_a)==1
    FUEL=FUEL.replace(_a,'''    elif mission(energy_automatic_fuel_purchase):
        t.x := v.fuel_trend + 50
        if t.trend > t.x:
            t.trend -= 100
'''+_a)
    _a='        if t.short > 1:\n            t.weeks := fuel_k/t.short\n';assert FUEL.count(_a)==1
    FUEL=FUEL.replace(_a,'''        if mission(bankruptcy_incoming_collapse) & !mission(energy_automatic_fuel_purchase):
            t.short := t.trend*-1
'''+_a)
    _a='    if t.buy == 1 & !flag(MDAE_no_trade) & !flag(recently_bought_fuel) & !mission(energy_automatic_fuel_purchase) & !mission(bankruptcy_incoming_collapse) & treasury > 0.15:\n';assert FUEL.count(_a)==1
    FUEL=FUEL.replace(_a,'''    # Millennium Dawn sells no fuel by hand once a financial collapse is announced, but a standing order goes on: so that is placed in time.
    # Without fuel a country loses half of its stability and a quarter of its taxes
    t.svc := debt_rate/max(potential_income, 0.001)
    if t.svc > 0.8 & t.trend < -1 & fuel_ratio < 0.9 & !flag(MDAE_no_trade) & !flag(recently_bought_fuel) & !mission(energy_automatic_fuel_purchase) & !mission(bankruptcy_incoming_collapse):
        buy_fuel_from_the_market_effect!
        '''+W('recently_bought_fuel',28)+'''
        activate_mission = energy_automatic_fuel_purchase
        set_country_flag = MDAE_standing_order
        v.fuel_new := 1
        '''+LOG("placed a standing order for fuel")+'''
    elif t.svc < 0.65 & flag(MDAE_standing_order) & !mission(bankruptcy_incoming_collapse):
        remove_mission = energy_automatic_fuel_purchase
        clr_country_flag = MDAE_standing_order
'''+_a.replace(' & treasury > 0.15',' & any(treasury > 0.15 | fuel_ratio < 0.1 | MDAE_mode == 1)'))
BUY=BUY.replace('§ONE1§','' if not P['one1'] else '''        if any(v.goal == 11 | v.goal == 21 | v.goal == 31 | v.goal == 41 | v.goal == 51):
            v.raised := v.week
''')
FUEL=FUEL.replace('§STOPF§','' if not P['stopf'] else '''    # the player ended the standing order: it is not ours any more
    if flag(MDAE_standing_order) & !mission(energy_automatic_fuel_purchase):
        clr_country_flag = MDAE_standing_order
''')
if __name__=='__main__':
    for n in('BUY','POLICY','LEASE','TREASURY','FUEL'):print(n,len(build(globals()[n]).split('\n')))
    print(build(LEASE)[:2500]);print(build(FUEL)[:2600])
POLICY=POLICY.replace('§FREE§','' if P['rcost'] else '            # a move without a price needs no Political Power that is kept for something else\n            if t.best_cost == 0:\n                t.need := 0\n')
POLICY=POLICY.replace('§ENDK§','' if not P['endk'] else '            # close to the financial collapse: Political Power is kept for what ends it\n            if t.endk > 0 & v.goal != 71 & v.goal != 73 & v.goal != 111 & v.goal != 83:\n                t.need += t.endk\n')
if not P.get('cur',1):POLICY=POLICY.replace('            MDAE_try_currency!\n','').replace('            MDAE_try_imf!\n','').replace('            MDAE_try_bailout!\n','')
