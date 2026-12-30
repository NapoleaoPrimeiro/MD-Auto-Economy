"""Part D: switching on and off, extras, weekly driver, triggers"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from gen10c import *
from gen10f import *
# Millennium Dawn's own tax and budget automation would work against the mod, so it is paused while the mod runs
OFF=['automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_crime_fighting','automation_budget_education_budget','automation_budget_health_budget','automation_budget_social_budget','automation_budget_military_spending']
OLDSET=['automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_crime_fighting','automation_budget_health_budget','automation_budget_social_budget']
START='''
MDAE_enable:
    set_country_flag = MDAE_enabled
    # internal number that only goes up, so that running games with an older build are recognised
    v.version := 121
    if !hasvar(automation_pp_reserve):
        automation_pp_reserve := 0
    v.saved_reinvest := int_reinvest_mode
    v.saved_rate := int_reinvest_rate
    if !hasvar(MDAE_mode):
        v.mode := 0
    if !hasvar(MDAE_end_year):
        v.end_year := 2035
    if !hasvar(MDAE_keep_pp):
        v.keep_pp := 0
    if !hasvar(MDAE_week):
        v.week := 0
        v.open := 0
        v.open_power := 0
        v.open_work := 0
        v.open_roads := 0
        v.open_chips := 0
        v.best_speed := 1
        v.leased := 0
    if !hasvar(MDAE_total_orders):
        v.total_orders := 0
    v.last_action := 0
    v.last_building := 0
    v.goal := 0
    v.goal_cost := 0
    v.goal_lump := 0
    v.ban1 := 0
    v.ban2 := 0
    v.ban_week := 0
    v.moves := 0
    v.orders := 0
    v.imports := 0
    v.turn := 0
    v.quiet := 0
    v.stale := 0
    v.forget := 0
    v.pp_worth := 1
    v.print_inc := 0
    v.months := 0
    v.revolt_left := 27
    v.year_growth := 0
    v.civs_free := num_of_civilian_factories
    v.debt_pct := debt/max(gdp_total, 0.05)*100
    v.debt_year := 0
    v.cycle_price := 0
    v.year_floor := g.year + 5
    v.worth := 1
    v.worth_now := 1
    v.max_infl := 0.12
    v.civ_years := §civ_years§
    v.ctax_share := 0.9
    v.ptax_share := 0.4
    v.peak := energy_consumption
    v.power_last := energy_consumption
    v.fuel_last := fuel_k
    v.fuel_new := 0
    v.fuel_trend := 0
    v.start_gdp := gdp_total
    v.start_debt := debt
    v.start_year := g.year
    v.gdp_last := gdp_total
    v.growth := 0
    # pause Millennium Dawn's tax and budget automation, remembering what the player had on
'''+''.join(f'''    if flag({x}):
        clr_country_flag = {x}
        set_country_flag = MDAE_off_{x}
''' for x in OFF)+'''    # its power-use policy is good, so that one is switched on
    if !flag(automation_energy_consumption_policy):
        set_country_flag = automation_energy_consumption_policy
        set_country_flag = MDAE_set_automation_energy_consumption_policy
    MDAE_count_room!
    MDAE_count_traded!
    # first look at the map, so that the very first decisions know what a factory is worth
    t.want_arms := 0
    t.fewslots := 0
    MDAE_look!
    v.worth := max(t.ref, 0.3)
    MDAE_look!
    v.worth_now := max(t.top, 0.3)

MDAE_disable:
    clr_country_flag = MDAE_enabled
    clr_country_flag = MDAE_settings
    int_reinvest_mode := v.saved_reinvest
    # newer Millennium Dawn versions use a share instead of a mode
    if hasvar(treasury_rate_with_interest):
        int_reinvest_rate := v.saved_rate
'''+''.join(f'''    if flag(MDAE_off_{x}):
        set_country_flag = {x}
        clr_country_flag = MDAE_off_{x}
''' for x in OFF)+''.join(f'''    if flag(MDAE_set_{x}):
        clr_country_flag = {x}
        clr_country_flag = MDAE_set_{x}
''' for x in ('automation_energy_consumption_policy','automation_combat_foreign_influence','int_auto_accept_investment_flag'))+'''
# A save made with version 0.4 to 0.6 is running: undo what that version switched on, then start the new one
MDAE_upgrade:
    if hasvar(MDAE_saved_reserve):
        automation_pp_reserve := v.saved_reserve
'''+''.join(f'''    if flag(MDAE_set_{x}):
        clr_country_flag = {x}
        clr_country_flag = MDAE_set_{x}
''' for x in OLDSET)+'''    MDAE_enable!
    log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: upgraded a running game to version 1.1"
'''
EXTRAS=f'''
# Research slots that a big or rich economy earns. Millennium Dawn makes you click for them.
MDAE_research_slots:
    if next_slot_from_gdp < 10 & !decision(gdp_gain_slot) & !flag(gdp_gain_industry_slot_flag) & gdp_total > g.gdp_slot[next_slot_from_gdp] & t.cash > 0.4:
        {W('gdp_gain_industry_slot_flag',240)}
        activate_decision = gdp_gain_slot
        g.research_screen_ui += 1
        {W('gdp_gain_industry_slot',90)}
        if hasvar(treasury_rate_with_interest):
            medium_expenditure = yes
        v.last_action := 95
        {LOG("started a research slot for the size of the economy")}
    if next_slot_from_gdp_c > 1 & next_slot_from_gdp_c < 7 & !decision(gdp_c_gain_slot) & !flag(gdp_gain_developmental_size_flag) & gdp_per_capita > g.gdp_c_slot[next_slot_from_gdp_c] & t.cash > 0.4:
        t.civ_need := 1
        if next_slot_from_gdp_c == 3:
            t.civ_need := 2
        elif next_slot_from_gdp_c == 4:
            t.civ_need := 5
        elif next_slot_from_gdp_c == 5:
            t.civ_need := 10
        elif next_slot_from_gdp_c == 6:
            t.civ_need := 30
        if num_of_civilian_factories > t.civ_need:
            {W('gdp_gain_developmental_size_flag',240)}
            activate_decision = gdp_c_gain_slot
            g.research_screen_ui += 1
            {W('gdp_c_gain_industry_slot',90)}
            if hasvar(treasury_rate_with_interest):
                medium_expenditure = yes
            v.last_action := 95
            {LOG("started a research slot for the wealth of the people")}

# Foreign offers: you pay 10% and keep the building, but the investor gains influence.
# A player who chose auto-reject is left alone.
MDAE_foreign_offers:
    # an investor with 50% of the influence can exploit or overthrow the country, so stop well before that
    t.top := influence_array_val[0]
    if !flag(int_auto_accept_investment_flag) & !flag(int_auto_reject_investment_flag) & t.top < §offer§ & any(treasury > 0.9 | gdp_total > 50) & !mission(bankruptcy_incoming_collapse):
        set_country_flag = int_auto_accept_investment_flag
        set_country_flag = MDAE_set_int_auto_accept_investment_flag
    elif flag(MDAE_set_int_auto_accept_investment_flag) & any(t.top > §offer2§ | mission(bankruptcy_incoming_collapse) | treasury < 0.4 & gdp_total < 50):
        clr_country_flag = int_auto_accept_investment_flag
        clr_country_flag = MDAE_set_int_auto_accept_investment_flag
    # foreign returns: let them grow in rich times, collect them when money is short
    if int_investments > 0:
        t.share := int_reinvest_rate
        if t.soft > 2 & interest_rate < 3:
            int_reinvest_mode := 1
            t.share := 1
        elif t.soft < 0.5:
            int_reinvest_mode := 0
            t.share := 0
        if hasvar(treasury_rate_with_interest):
            int_reinvest_rate := t.share

# Millennium Dawn's own influence defense costs 100 Political Power every 100 days, which the economy needs.
# So it only runs when one foreign country comes close to the 50% that would let it exploit or overthrow yours.
MDAE_influence_defense:
    t.top := influence_array_val[0]
    if t.top > 44 & !flag(automation_combat_foreign_influence):
        set_country_flag = automation_combat_foreign_influence
        set_country_flag = MDAE_set_automation_combat_foreign_influence
    elif t.top < 38 & flag(MDAE_set_automation_combat_foreign_influence):
        clr_country_flag = automation_combat_foreign_influence
        clr_country_flag = MDAE_set_automation_combat_foreign_influence
'''
if P['un']:EXTRAS+=f'''
# The United Nations share out aid: factories, faster construction and research, more productivity. Every country under
# the limits may simply ask for it, but the game's own AI never does.
MDAE_un_aid:
    if {{has_dynamic_modifier = {{ modifier = united_nations_member }}}} & !flag(MDAE_un_wait):
        t.ask := 0
        if !flag(is_getting_ido_subsidies) & mod.production_speed_buildings_factor < g.target_const_speed_mod & industrial_complex_total < g.target_civ_count & total_unemployed_percentage_display >= 0.05:
            add_to_array = {{ global.unido_recipients = THIS }}
            set_country_flag = is_getting_ido_subsidies
            t.ask := 1
        if !flag(is_getting_esco_subsidies) & mod.research_speed_factor < g.target_research_speed_mod & political_power_daily < 7:
            add_to_array = {{ global.unesco_recipients = THIS }}
            set_country_flag = is_getting_esco_subsidies
            t.ask := 1
        if !flag(is_getting_cdf_subsidies) & overall_productivity < g.world_productivity_target & gdp_total < 1000:
            add_to_array = {{ global.uncdf_recipients = THIS }}
            set_country_flag = is_getting_cdf_subsidies
            t.ask := 1
        if t.ask == 1:
            if !{{has_dynamic_modifier = {{ modifier = un_aid_subsidies_modifier }}}}:
                add_dynamic_modifier = {{ modifier = un_aid_subsidies_modifier }}
            calcluate_program_distributions!
            {W('MDAE_un_wait',90)}
            v.last_action := 115
            {LOG("asked the United Nations for aid")}
'''
# taken over from version 0.6, where it was tested; only the conditions at the top changed
FOREIGN='''
# Sends normal investment offers to friends: subjects, allies, then countries that like you.
# The money becomes foreign investment capital that pays interest. The other country may refuse.
MDAE_foreign_invest = {
	if = {
		limit = {
			check_variable = { mdt_soft > 2.5 }
			check_variable = { mdt_cash > 4 }
			check_variable = { interest_rate < 4 }
			check_variable = { gdp_total > 100 }
			check_variable = { active_projects < 15 }
			# newer Millennium Dawn versions send offers in another way
			NOT = { has_variable = treasury_rate_with_interest }
			NOT = { has_country_flag = MDAE_foreign_wait }
			NOT = { has_country_flag = MDAE_no_foreign }
		}
		set_temp_variable = { mdt_spare = { value = treasury subtract = MDAE_reserve } }
		# Civilian factory (1) when rich enough, otherwise infrastructure (4)
		set_temp_variable = { mdt_type = 4 }
		set_temp_variable = { mdt_civ_price = { value = global.build_cost_array^1 multiply = 1.3 } }
		if = {
			limit = { check_variable = { mdt_spare > mdt_civ_price } }
			set_temp_variable = { mdt_type = 1 }
		}
		set_temp_variable = { mdt_most = -1 }
		set_temp_variable = { mdt_found = 0 }
		every_other_country = {
			limit = {
				is_ai = yes
				has_war = no
				has_opinion = { target = ROOT value > 20 }
				check_variable = { interest_rate < 8 }
				check_variable = { treasury > 2 }
				NOT = { has_country_flag = int_auto_reject_investment_flag }
				NOT = { has_country_flag = not_investment_target }
				NOT = { has_country_flag = recently_refused_investment@ROOT }
				NOT = { has_active_mission = bankruptcy_incoming_collapse }
				ROOT = { NOT = { has_country_flag = this_investment_offer_pending@PREV } }
			}
			set_temp_variable = { mdt_friend = 10 }
			if = {
				limit = { check_variable = { gdp_per_capita < 15 } }
				add_to_temp_variable = { mdt_friend = 10 }
			}
			if = {
				limit = { OR = { is_subject_of = ROOT is_in_faction_with = ROOT } }
				add_to_temp_variable = { mdt_friend = 50 }
			}
			every_controlled_state = {
				limit = {
					is_in_home_area = yes
					AI_no_investment_in_these_states = yes
					NOT = { is_in_array = { array = projects_in_state value = ROOT.id } }
					OR = {
						AND = {
							check_variable = { mdt_type = 1 }
							free_building_slots = { building = industrial_complex size > 0 include_locked = no }
						}
						AND = {
							check_variable = { mdt_type = 4 }
							free_building_slots = { building = infrastructure size > 0 include_locked = no }
						}
					}
				}
				set_temp_variable = { mdt_s = { value = mdt_friend add = building_level@infrastructure } }
				if = {
					limit = { check_variable = { mdt_s > mdt_most } }
					set_temp_variable = { mdt_most = mdt_s }
					set_temp_variable = { mdt_state = THIS.id }
					set_temp_variable = { mdt_target = PREV.id }
					set_temp_variable = { mdt_found = 1 }
				}
			}
		}
		# Try again in a month, also when nobody was suitable
		set_country_flag = { flag = MDAE_foreign_wait value = 1 days = 30 }
		if = {
			limit = { check_variable = { mdt_found = 1 } }
			# Same steps as the Invest button. Place -1 of these lists is where Millennium Dawn keeps the offer
			# that is being prepared; places 0 to 14 belong to running projects
			set_variable = { project_building_type^-1 = mdt_type }
			set_variable = { project_build_amount^-1 = 1 }
			var:mdt_state = { ROOT = { update_gui = yes } }
			set_temp_variable = { mdt_need = { value = project_monetary_cost^-1 add = MDAE_reserve } }
			if = {
				limit = { check_variable = { treasury > mdt_need } }
				set_variable = { investments_state_target = mdt_state }
				set_variable = { investments_nation_target = mdt_target }
				var:mdt_target = {
					ROOT = { set_country_flag = { flag = this_investment_offer_pending@PREV days = 90 value = 1 } }
					log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: sent an investment offer to [THIS.GetName]"
				}
				refresh_investment_gui = yes
				country_event = investments_event.3
				set_variable = { MDAE_last_action = 96 }
			}
		}
	}
}

# Sells spare power to one neighbour at a time through Millennium Dawn's energy load sharing.
# Pays its 50 Political Power and only picks AI neighbours whose own rules would accept.
# All partners stop receiving power if the total cannot be covered, so a wide margin is kept.
MDAE_energy_sales = {
	if = {
		limit = {
			NOT = { has_global_flag = GAME_RULE_disable_energy_load_sharing }
			NOT = { has_country_flag = energy_load_sharing_recipient }
			NOT = { has_country_flag = MDAE_energy_wait }
			NOT = { has_country_flag = MDAE_no_foreign }
			NOT = { has_active_mission = bankruptcy_incoming_collapse }
			check_variable = { mdt_free_pp > 150 }
			check_variable = { energy_balance > 10 }
		}
		# Already promised
		set_temp_variable = { mdt_promised = 0 }
		for_each_scope_loop = {
			array = energy_load_sharing_nations
			set_temp_variable = { mdt_promised = { value = energy_difference_variable multiply = -1 max = 0 add = mdt_promised } }
		}
		set_temp_variable = { mdt_room = { value = energy_balance multiply = 0.6 subtract = MDAE_power_growth subtract = MDAE_reactor_lost subtract = mdt_promised } }
		set_temp_variable = { mdt_most = 2 }
		set_temp_variable = { mdt_found = 0 }
		every_neighbor_country = {
			limit = {
				is_ai = yes
				has_an_energy_deficit = yes
				NOT = { has_government = nationalist }
				NOT = { has_country_flag = energy_load_sharing_recipient }
				NOT = { has_country_flag = closed_embassy_@ROOT }
				ERI_is_not_transitional_government = yes
				has_war_with_or_allies_have_war_with_ROOT = no
				has_opinion = { target = ROOT value > 10 }
				NOT = { is_in_array = { THIS.energy_load_sharing_nations = ROOT.id } }
				NOT = { is_in_array = { ROOT.energy_load_sharing_nations = THIS.id } }
				ROOT = { NOT = { has_country_flag = recently_rejected_propose_energy_load_sharing_@PREV } }
			}
			# Biggest deficit that still fits
			set_temp_variable = { mdt_need = { value = energy_difference_variable multiply = -1 } }
			if = {
				limit = {
					check_variable = { mdt_need > mdt_most }
					check_variable = { mdt_need < mdt_room }
				}
				set_temp_variable = { mdt_most = mdt_need }
				set_temp_variable = { mdt_target = THIS.id }
				set_temp_variable = { mdt_found = 1 }
			}
		}
		if = {
			limit = { check_variable = { mdt_found = 1 } }
			add_political_power = -50
			set_country_flag = { flag = MDAE_energy_wait value = 1 days = 90 }
			var:mdt_target = {
				set_country_flag = energy_load_sharing_recipient
				ROOT = {
					add_to_array = { energy_load_sharing_nations = PREV.id }
					set_country_flag = { flag = recently_accepted_energy_load_sharing_@PREV value = 1 days = 90 }
				}
				log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: started selling energy to [THIS.GetName]"
			}
			calculate_energy_load_sharing = yes
			ingame_update_setup = yes
			var:mdt_target = { ingame_update_setup = yes }
			set_variable = { MDAE_last_action = 97 }
		}
	}
}
'''
FOREIGN+='''
# Finds the seller with the most reactor fuel that would say yes. Conditions and numbers are those of
# purchase_reactor_grade_material in Millennium Dawn (visible, selectable, ai_acceptance)
MDAE_find_seller = {
	set_temp_variable = { mdt_found = 0 }
	set_temp_variable = { mdt_most = 4999 }
	for_each_scope_loop = {
		array = global.enrichment_countries
		if = {
			limit = {
				exists = yes
				is_ai = yes
				has_war = no
				has_enrichment_facilities = yes
				has_reactor_material_stockpile = yes
				ERI_is_not_transitional_government = yes
				check_variable = { total_nuclear_reactor_fuel_production > nuclear_fuel_consumption }
				NOT = { any_allied_country = { has_war_with = ROOT } }
				NOT = { has_country_flag = recently_refused_diplomatic_action@ROOT }
				ROOT = { NOT = { has_country_flag = recently_purchased_reactor_material_from_@PREV } }
			}
			# -10 to start with and +15 because it makes more than it uses, then opinion and difficulty
			set_temp_variable = { mdt_yes = { value = opinion@ROOT multiply = 0.1 add = 5 } }
			set_temp_variable = { mdt_x = { value = 2 subtract = global.difficulty multiply = 5 } }
			add_to_temp_variable = { mdt_yes = mdt_x }
			if = {
				limit = { is_in_faction_with = ROOT }
				add_to_temp_variable = { mdt_yes = 10 }
			}
			if = {
				limit = { has_idea = NATO_member ROOT = { has_idea = NATO_member } }
				add_to_temp_variable = { mdt_yes = 10 }
			}
			if = {
				limit = { has_idea = CSTO_member ROOT = { has_idea = CSTO_member } }
				add_to_temp_variable = { mdt_yes = 10 }
			}
			if = {
				limit = {
					OR = {
						AND = { original_tag = CHI ROOT = { OR = { original_tag = USA original_tag = TAI original_tag = JAP } } }
						AND = { original_tag = USA ROOT = { original_tag = CHI } }
						AND = { original_tag = TAI ROOT = { original_tag = CHI } }
						AND = { original_tag = JAP ROOT = { original_tag = CHI } }
					}
				}
				add_to_temp_variable = { mdt_yes = -25 }
			}
			if = {
				limit = {
					OR = {
						AND = { original_tag = SOV ROOT = { OR = { has_idea = NATO_member original_tag = FRA } } }
						AND = { has_idea = NATO_member ROOT = { original_tag = SOV } }
						AND = { original_tag = FRA ROOT = { original_tag = SOV } }
					}
				}
				add_to_temp_variable = { mdt_yes = -15 }
			}
			if = {
				limit = {
					check_variable = { mdt_yes > 0 }
					check_variable = { var_reactor_material_stockpile > mdt_most }
				}
				set_temp_variable = { mdt_most = var_reactor_material_stockpile }
				set_temp_variable = { mdt_target = THIS.id }
				set_temp_variable = { mdt_found = 1 }
			}
		}
	}
}

# The deal itself, exactly as in Millennium Dawn
MDAE_reactor_deal = {
	add_political_power = -25
	var:mdt_target = {
		set_temp_variable = { change_resource = -5000 }
		change_reactor_grade_material_effect = yes
		set_temp_variable = { treasury_change = 4 }
		modify_treasury_effect = yes
		ROOT = {
			set_temp_variable = { change_resource = 5000 }
			change_reactor_grade_material_effect = yes
			set_temp_variable = { treasury_change = -4 }
			modify_treasury_effect = yes
			set_country_flag = { flag = recently_purchased_reactor_material_from_@PREV value = 1 days = 90 }
		}
		update_money_dirty_variable = yes
		log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: bought 5000 kg of reactor fuel from [THIS.GetName]"
	}
}
'''
WEEK='''
MDAE_weekly:
    if any(!hasvar(MDAE_version) | MDAE_version < 100):
        MDAE_upgrade!
    # a game that started with version 1.0 needs nothing else, only the new number
    if MDAE_version < 121:
        v.version := 121
    v.week += 1
    t.moved := 0
    # the plan is over but the game goes on: plan five more years
    if g.year >= v.end_year:
        v.end_year += 5
    v.print_inc *= 0.97
    update_economic_cycle_cost!
    MDAE_count_traded!
    MDAE_treasury!
    MDAE_reactor_fuel!
    MDAE_policy!
    if !flag(MDAE_no_tricks):
        MDAE_lease!
    MDAE_read!
    v.civs_free := t.civs
    # numbers for the panel
    v.debt_pct := debt/t.gdp*100
    v.debt_year := debt_rate*5200/t.gdp
    v.year_floor := g.year + 5
    MDAE_fuel!
    if !flag(MDAE_no_build):
        MDAE_build!
    MDAE_read!
    t.free_pp := political_power - v.keep_pp - v.goal_cost
    MDAE_research_slots!
    MDAE_influence_defense!
    MDAE_foreign_offers!
    MDAE_foreign_invest!
    MDAE_energy_sales!
'''+('''    if !flag(MDAE_no_foreign):
        MDAE_un_aid!
''' if P['un'] else '')+'''
MDAE_monthly_report:
    MDAE_count_room!
    # months left until a running revolt turns into a civil war (850 days)
    if mission(MD_incoming_revolt):
        v.revolt_left := max(v.revolt_left - 1, 1)
    else:
        v.revolt_left := 28
    v.growth := (gdp_total/max(v.gdp_last, 0.01) - 1)*100
    v.months += 1
    if v.months >= 12:
        v.months := 0
        v.gdp_last := gdp_total
        v.year_growth := v.growth
    log = "[GetDateText]: AUTO ECONOMY REPORT [THIS.GetTag]: GDP [?gdp_total|2]b (start [?MDAE_start_gdp|2]b) GDP/C [?gdp_per_capita|2] treasury [?treasury|2]b weekly [?treasury_rate|3]b debt [?debt|2]b interest [?interest_rate|2] inflation [?inflation_rate_var|3] stability [?stability|2] unemployment [?total_unemployed_percentage_display|3] taxes [?corporate_tax_rate|0]/[?population_tax_rate|0] civs [?num_of_civilian_factories|0] free slots [?MDAE_free|0] open orders [?MDAE_open|0] PP [?political_power|0] saving for move [?MDAE_goal|0] costing [?MDAE_goal_cost|0]"
'''
# the same as the three "leave" buttons of Millennium Dawn's United Nations window, price included
if P['un']:FOREIGN+=''.join(f'''
# Leaves the program {t}: 100 Political Power and a worse opinion of the other members for some years
MDAE_leave_un_{k} = {{
	remove_ideas = un_aid_{k}_member
	every_collection_element = {{
		input = {{ input = collection:un_general_assembly_members_collection }}
		add_opinion_modifier = {{ target = ROOT modifier = left_un_{k} }}
		remove_opinion_modifier = {{ target = ROOT modifier = un_{k}_member }}
	}}
	add_political_power = -100
	set_country_flag = update_{k}
	calculate_base_program_contributions = yes
	calculate_un_program_budgets = yes
	ingame_update_setup = yes
}}
''' for k,t in(('esco','for education, science and culture'),('ido','for industry'),('cdf','for poor countries')))
# bankruptcy: Millennium Dawn's own effects of the four decisions, copied from its file
def _bk():
    from pdx import parse
    f=open(HERE+'md203/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read();out=''
    for n in('bankruptcy_default_on_debts','debt_default_concessions_to_the_imf','debt_default_political_concessions_to_biggest_influencer','debt_default_political_concessions_to_second_biggest_influencer'):
        i=re.search(r'^\t'+n+r' = \{',f,re.M).start();i=f.index('complete_effect = {',i)+19;d=1;j=i
        while d:d+={'{':1,'}':-1}.get(f[j],0);j+=1
        b=[l[2:] for l in f[i:j-1].split('\n') if l.strip() and not l.strip().startswith(('log =','custom_effect_tooltip','#'))]
        out+=f'\t# {n}\n'+'\n'.join(b)+'\n'+('' if n=='bankruptcy_default_on_debts' else '\tadd_political_power = -25\n')
    return out
if P['dflt']:FOREIGN+='''
# Goes bankrupt and settles it at once with the IMF and the two countries with the most influence, 25 Political Power each.
MDAE_default = {
'''+_bk()+'''	ingame_update_setup = yes
}
'''
TRIG_OLD=open(HERE+'base_triggers.txt').read()
def trig_text():
    a=TRIG_OLD.index('MDAE_cycle_allowed');a=TRIG_OLD.rindex('# A crisis blocks',0,a);t=TRIG_OLD[:a].rstrip()+'\n'
    if P['dflt']:t+='''
# Bankruptcy makes sense and can be settled on the same day
MDAE_can_default = {
	is_subject = no
	# Millennium Dawn's bankruptcy sets every subject free, so a country that has any never does it by itself
	NOT = { num_subjects > 0 }
	has_war = no
	is_full_state = yes
	interest_rate_higher_than_15 = yes
	treasury_lower_than_5 = yes
	check_variable = { debt > 3 }
	check_variable = { influence_array^num > 1 }
	check_variable = { domestic_influence_amount > §dinf§ }
	NOT = { has_active_mission = debt_default_main_mission }
	NOT = { has_country_flag = MDAE_x_default }
}
'''.replace('§dinf§',str(P['dinf']))
    return t
HEAD='''# Auto Economy for Millennium Dawn, version 1.1
# Every action pays the normal Political Power and money price. Buildings are ordered with
# instant_build = no, so they go through your construction queue and use your factories.
# Runs in country scope with ROOT = the same country.
'''
PARTS=[START,WEEK,READ,TREASURY,REACTOR,POLICY,TRY_BIG]+([TRY_UN] if P['un'] else [])+[TRY_CALM,TRY_LAWS,TRY_LAW2,TRY_TAX,TRY_CASH,TRY_CURRENCY,TRY_SLOT,BUY,LEASE,FUEL,BUILD,PREP,SCAN,ORDER,TRACK,MONTH,EXTRAS]+FPARTS
def effects():
    return HEAD+'\n'+'\n'.join(build(p).strip('\n')+'\n' for p in PARTS)+FOREIGN
def write(d):
    import os
    for s in('scripted_effects','scripted_triggers'):os.makedirs(d+'/common/'+s,exist_ok=True)
    open(d+'/common/scripted_effects/MDAE_effects.txt','w').write(effects())
    open(d+'/common/scripted_triggers/MDAE_triggers.txt','w').write(trig_text())
if __name__=='__main__':
    import sys
    write(sys.argv[1] if len(sys.argv)>1 else HERE+'out/MD_Auto_Economy');e=effects();print(len(e.split('\n')),'lines',len(e))
