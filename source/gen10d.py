"""Part D: switching on and off, extras, weekly driver, triggers"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from gen10c import *
from gen10f import *
import gen10g,gen10i,gen10l,vers
# Millennium Dawn's own tax and budget automation would work against the mod, so it is paused while the mod runs
OFF=['automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_crime_fighting','automation_budget_education_budget','automation_budget_health_budget','automation_budget_social_budget','automation_budget_military_spending']
OLDSET=['automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_crime_fighting','automation_budget_health_budget','automation_budget_social_budget']
START='''
MDAE_enable:
    set_country_flag = MDAE_enabled
    # internal number that only goes up, so that running games with an older build are recognised
    v.version := '''+('160' if VT=='1.5' else '150' if P['rec'] else '140')+'''
    if !hasvar(automation_pp_reserve):
        automation_pp_reserve := 0
    v.saved_reinvest := int_reinvest_mode
    v.saved_rate := int_reinvest_rate
    if !hasvar(MDAE_mode):
        v.mode := §mode0§
'''+('' if not P['wary'] else '''    if !hasvar(MDAE_war_year):
        v.war_year := 0
''')+('' if not P['wsign'] else '''    v.foe := 0
''')+'''    if !hasvar(MDAE_end_year):
'''+('        v.end_year := §endy§\n' if P['endy'] else '        v.end_year := g.year + §yplan§\n')+'''    if !hasvar(MDAE_keep_pp):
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
    v.tech1 := 0
    v.tech2 := 0
    v.tech3 := 0
    v.tech4 := 0
    v.goal := 0
    v.goal_cost := 0
    v.goal_lump := 0
    clear_array = MDAE_refused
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
'''+('    v.crash := 0\n' if not P['crs'] and (P['ask'] or P['fleew'] or P['endw']) else '')+'''    v.year_growth := 0
    v.civs_free := num_of_civilian_factories
    v.debt_pct := debt/max(gdp_total, 0.05)*100
    v.debt_year := 0
'''+('' if not P['homeh'] else '''    v.tight := 0
''')+''''''+('    v.sat_turn := 0\n' if P['sats'] else '')+'''    v.cycle_price := 0
    v.year_floor := g.year + 5
    v.worth := 1
    v.worth_now := 1
    v.max_infl := §minf§
    v.civ_years := §civ_years§
    v.ctax_share := 0.9
    v.ptax_share := 0.4
'''+('    MDAE_power_need!\n    v.peak := t.use\n    v.power_last := t.use\n' if P['epol'] else '    v.peak := energy_consumption\n    v.power_last := energy_consumption\n')+'''    v.fuel_last := fuel_k
    v.fuel_new := 0
    v.fuel_trend := 0
    v.start_gdp := gdp_total
    v.start_debt := debt
    v.start_year := g.year
'''+('' if not P['rec'] else '''    if !flag(MDAE_no_record):
        MDAE_record_game!
''')+'''    v.gdp_last := gdp_total
    v.growth := 0
'''+('' if not P['cgrow'] else '''    v.trend := 0
    v.quarter := 0
'''+''.join(f'    v.gdp_q{i} := gdp_total\n' for i in(1,2,3,4)))+'''    # pause Millennium Dawn's tax and budget automation, remembering what the player had on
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
    MDAE_research!
    MDAE_focus_advice!
    MDAE_market!

'''+('' if not P['crs'] else '''# Weeks since Millennium Dawn announced the financial collapse, which comes after 51. Counted even while the automation is off
MDAE_watch:
    if mission(bankruptcy_incoming_collapse):
        v.crash += 1
    elif v.crash > 0:
        v.crash := 0

''')+('' if not P['stopf'] else '''# The standing order for fuel goes on by itself, so it has to end when the mod no longer looks after it
MDAE_end_fuel_order:
    if flag(MDAE_standing_order):
        if mission(energy_automatic_fuel_purchase):
            remove_mission = energy_automatic_fuel_purchase
        clr_country_flag = MDAE_standing_order

''')+'''MDAE_disable:
    clr_country_flag = MDAE_enabled
'''+('' if not P['stopf'] else '    MDAE_end_fuel_order!\n')+'''    MDAE_focus_off!
    if flag(MDAE_space):
        MDAE_satellites_end!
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
''' for x in OLDSET)+('''    # "civilian" was only "no military factories" then
    if v.mode == 1:
        v.mode := 0
''' if P['dual'] else '')+'''    MDAE_enable!
    log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: upgraded a running game to version §VERT§"
'''
SATS='''# Satellites: navigation satellites make every construction faster, communication satellites give more Political Power.
# Millennium Dawn can build and launch them by itself, but only after a click, and its own plans can get stuck.
# So the mod gives it the plan: one satellite on each rocket, and only when the bonus is worth the price.
MDAE_satellites:
    t.want0 := 0
    t.want1 := 0
    if {has_completed_space_program = yes} & !flag(MDAE_no_sats) & !mission(bankruptcy_incoming_collapse) & t.soft > -4 & any(t.lowmoney == 0 | flag(MDAE_space)) & any(flag(MDAE_space) | !flag(space_auto_active)):
        space_auto_refresh_targets!
        t.o := var_space_auto_newest_olv - 101
        t.lift := 0
        if t.o >= 0:
            t.lift := g.OLV_payload_mass_array[t.o]
        t.n := space_auto_newest_array[0]
        t.s := space_auto_short_array[0]
        if t.n > 0 & t.s > 0 & t.o >= 0:
            t.i := t.n - 1
            t.m := t.i + 0
            # what faster construction brings in §spy§ years, in % of GDP
            t.gain := (g.GNSS_civ_production_speed_buildings_factor_max_array[t.i] - var_GNSS_civ_production_speed_buildings_factor)*t.bg/t.speed*§spy§
            t.price := (g.prod_11_price_unit[t.i] + g.prod_10_price_unit[t.o])*t.s*200/t.gdp
            # a rocket too weak for the newest satellite would launch old ones that do not count
            if g.sat_mass_array[t.m] <= t.lift & t.gain > t.price & any(t.price < §spc§ | flag(MDAE_space)):
                t.want0 := 120 + t.n
        t.n := space_auto_newest_array[1]
        t.s := space_auto_short_array[1]
        if t.n > 0 & t.s > 0 & t.o >= 0:
            t.i := t.n - 1
            t.m := t.i + 12
            # what more Political Power brings in §spy§ years, in % of GDP
            # one satellite serves only some states, and an overloaded network loses most of its bonus
            t.full := 2 - max(num_controlled_states*100/max(g.COM_sat_system_max_array[t.i]*COM_sat_receiver_tech_array[t.i], 1), 1)
            t.full := max(g.COM_civ_political_power_factor_max_array[t.i]*t.full, g.COM_civ_political_power_factor_min_array[t.i])
            t.gain := (t.full - var_COM_civ_political_power_factor)*political_power_daily*t.ppd*§spy§
            t.price := (g.prod_12_price_unit[t.i] + g.prod_10_price_unit[t.o])*t.s*200/t.gdp
            # a rocket too weak for the newest satellite would launch old ones that do not count
            if g.sat_mass_array[t.m] <= t.lift & t.gain > t.price & any(t.price < §spc§ | flag(MDAE_space)):
                t.want1 := 140 + t.n
    # both kinds have their own production line: take turns, so that both lines keep working
    t.sat := t.want0
    if any(t.sat == 0 | v.sat_turn == 1 & t.want1 > 0):
        t.sat := t.want1
    v.sat_turn := 1 - v.sat_turn
    if t.sat > 0:
        if !flag(MDAE_space):
            set_country_flag = MDAE_space
            v.saved_preset := var_space_auto_preset
            v.saved_flights := var_space_auto_flights
            if flag(space_auto_stockpile):
                set_country_flag = MDAE_space_stock
            log = "[GetDateText]: AUTO ECONOMY [THIS.GetTag]: started a satellite program"
        clear_array = space_auto_manifest_array
        add_to_array = { space_auto_manifest_array = mdt_sat }
        var_space_auto_preset := 8
        var_space_auto_flights := 10
        set_country_flag = space_auto_active
        set_country_flag = space_auto_stockpile
    elif flag(MDAE_space):
        MDAE_satellites_end!

§SPLIT§MDAE_satellites_end:
    clr_country_flag = MDAE_space
    clr_country_flag = space_auto_active
    if flag(MDAE_space_stock):
        clr_country_flag = MDAE_space_stock
    else:
        clr_country_flag = space_auto_stockpile
    var_space_auto_preset := v.saved_preset
    var_space_auto_flights := max(v.saved_flights, 1)
    clear_array = space_auto_manifest_array

'''.split('§SPLIT§')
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

'''+(SATS[0]+SATS[1] if P['sats'] else '# Gives the settings of the satellite program back (only for games that started with version 1.1)\n'+SATS[1])+f'''# Foreign offers: you pay 10% and keep the building, but the investor gains influence.
# A player who chose auto-reject is left alone.
MDAE_foreign_offers:
    # an investor with 50% of the influence can exploit or overthrow the country, so stop well before that
    t.top := influence_array_val[0]
'''+('''    # The strongest one is turned away first, for a week at a time, as if you had refused its last offer. The others stay welcome.
    if t.top > §hold§ & flag(MDAE_set_int_auto_accept_investment_flag):
        MDAE_hold_top_investor!
''' if P['hold']<50 else '')+f'''    if !flag(int_auto_accept_investment_flag) & !flag(int_auto_reject_investment_flag) & t.top < §offer§ & any(treasury > 0.9 | gdp_total > 50) & !mission(bankruptcy_incoming_collapse):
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
# Millennium Dawn's own mark for a refused offer: this investor looks at other countries first
MDAE_hold_top_investor = {
	if = {
		limit = { check_variable = { influence_array^0 > 0 } }
		var:influence_array^0 = {
			ROOT = {
				set_country_flag = { flag = recently_refused_investment@PREV value = 1 days = 8 }
			}
		}
	}
}

'''*(P['hold']<50)+'''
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

# Finds the power that would sign an investment treaty (move 160) or a trade agreement (move 161) and that helps most.
# Foreign investors only look at the countries on their list, which is made again every January. Friends are on it almost every
# year, and a friend is a country they like more than 75. The treaty adds 30 to that, the agreement 25.
# Conditions and numbers are those of propose_mutual_investment_treaty and propose_improved_trade_agreement in
# Millennium Dawn (visible, selectable, ai_acceptance)
MDAE_find_partner = {
	set_temp_variable = { mdt_most = 0 }
	set_temp_variable = { mdt_near = 0 }
	set_variable = { MDAE_friends = 0 }
	set_variable = { MDAE_almost = 0 }
	# the part of the year that is left
	set_temp_variable = { mdt_left = { value = 13 subtract = global.month multiply = 0.0833 } }
	for_each_loop = {
		array = global.PR_regional_or_greater_powers
		value = v
		var:v = {
			if = {
				limit = {
					exists = yes
					is_ai = yes
					NOT = { tag = ROOT }
					NOT = { has_war_with = ROOT }
					NOT = { any_allied_country = { has_war_with = ROOT } }
					NOT = { has_government = nationalist }
					embassy_with_root_closed = no
					ERI_is_not_transitional_government = yes
					# only those who can pay for projects
					check_variable = { interest_rate < 8 }
					check_variable = { debt_ratio < 2.5 }
					NOT = { has_active_mission = bankruptcy_incoming_collapse }
				}
				set_temp_variable = { mdt_op = opinion@ROOT }
				set_temp_variable = { mdt_yes = { value = mdt_op multiply = 0.1 subtract = 25 } }
				set_temp_variable = { mdt_x = { value = 2 subtract = global.difficulty multiply = 5 } }
				add_to_temp_variable = { mdt_yes = mdt_x }
				if = {
					limit = { has_government = ROOT }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { has_idea = NATO_member ROOT = { has_idea = NATO_member } }
					add_to_temp_variable = { mdt_yes = 10 }
				}
				if = {
					limit = {
						OR = { has_idea = EU_member tag = SWI }
						ROOT = { has_idea = EU_member }
					}
					add_to_temp_variable = { mdt_yes = 15 }
				}
				if = {
					limit = { is_in_faction_with = ROOT }
					add_to_temp_variable = { mdt_yes = 10 }
				}
				if = {
					limit = { is_subject_of = ROOT }
					add_to_temp_variable = { mdt_yes = 10 }
				}
				if = {
					limit = { influence_higher_10 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { influence_higher_20 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { influence_higher_30 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { influence_higher_40 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { influence_higher_50 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				if = {
					limit = { influence_higher_60 = yes }
					add_to_temp_variable = { mdt_yes = 5 }
				}
				# every January each power picks the countries where its companies may invest that year. An agreement works
				# only while we are on that list. Newer Millennium Dawn versions put every treaty partner on it
				set_temp_variable = { mdt_on = 0 }
				set_temp_variable = { mdt_new = 0 }
				if = {
					limit = { ROOT = { has_variable = treasury_rate_with_interest } }
					set_temp_variable = { mdt_new = §trv§ }
				}
				if = {
					limit = { is_in_array = { investment_targets = ROOT } }
					set_temp_variable = { mdt_on = 1 }
				}
				# which of the two agreements is still open
				set_temp_variable = { mdt_ta = 0 }
				set_temp_variable = { mdt_tb = 0 }
				if = {
					limit = {
						NOT = { has_country_flag = mutual_investment_treaty_@ROOT }
						NOT = { is_in_array = { investment_treaty_partners = ROOT } }
						NOT = { has_country_flag = has_recently_canceled_mif_treaty_@ROOT }
					}
					set_temp_variable = { mdt_ta = 30 }
				}
				if = {
					limit = {
						NOT = { has_country_flag = trade_agreement@ROOT }
						NOT = { is_in_array = { trade_agreement_partners = ROOT } }
						NOT = { has_country_flag = has_recently_canceled_trade_agreement_@ROOT }
						NOT = { has_country_flag = rejected_trade_agreement_@ROOT }
						OR = {
							NOT = { tag = SWI }
							ROOT = { has_idea = EU_member }
							has_opinion = { target = ROOT value > 50 }
						}
					}
					set_temp_variable = { mdt_tb = 25 }
				}
				if = {
					# a partner whose companies come this year
					limit = {
						check_variable = { mdt_on > 0 }
						OR = {
							check_variable = { mdt_ta = 0 }
							check_variable = { mdt_tb = 0 }
						}
					}
					ROOT = { add_to_variable = { MDAE_friends = 1 } }
				}
				# richer powers can pay for more projects
				set_temp_variable = { mdt_rich = { value = gdp_total multiply = 0.001 clamp = { min = 0.6 max = 1 } } }
				if = {
					# its companies may come, but it does not like us enough to sign: the panel tells the player how much is missing
					limit = {
						check_variable = { mdt_ta > 0 }
						check_variable = { mdt_tb > 0 }
						OR = {
							check_variable = { mdt_on > 0 }
							check_variable = { mdt_new > 0 }
						}
						OR = {
							NOT = { check_variable = { mdt_yes > 0 } }
							NOT = { check_variable = { mdt_op > 25 } }
						}
					}
					set_temp_variable = { mdt_x = { value = mdt_yes multiply = -10 } }
					set_temp_variable = { mdt_x = { value = 25 subtract = mdt_op max = mdt_x add = 1 } }
					set_temp_variable = { mdt_w = { value = mdt_x add = 15 } }
					set_temp_variable = { mdt_w = { value = mdt_rich divide = mdt_w } }
					if = {
						limit = {
							check_variable = { mdt_x < 75 }
							check_variable = { mdt_w > mdt_near }
						}
						set_temp_variable = { mdt_near = mdt_w }
						ROOT = {
							set_variable = { MDAE_almost = PREV.id }
							set_variable = { MDAE_almost_need = mdt_x }
						}
					}
				}
				if = {
					limit = {
						check_variable = { mdt_yes > 0 }
						check_variable = { mdt_ta > 0 }
						check_variable = { mdt_op > 25 }
					}
					set_temp_variable = { mdt_w = { value = mdt_on multiply = mdt_left add = §trf§ max = mdt_new multiply = mdt_rich } }
					if = {
						limit = { check_variable = { mdt_w > mdt_most } }
						set_temp_variable = { mdt_most = mdt_w }
						set_temp_variable = { mdt_partner = THIS.id }
						set_temp_variable = { mdt_kind = 160 }
					}
				}
				if = {
					limit = {
						check_variable = { mdt_yes > 0 }
						check_variable = { mdt_tb > 0 }
						check_variable = { mdt_op > 20 }
					}
					if = {
						# without the treaty a newer version does not put us on the list either
						limit = { check_variable = { mdt_ta > 0 } }
						set_temp_variable = { mdt_new = 0 }
					}
					set_temp_variable = { mdt_w = { value = mdt_on multiply = mdt_left add = §trf§ max = mdt_new multiply = mdt_rich multiply = 0.95 } }
					if = {
						limit = { check_variable = { mdt_w > mdt_most } }
						set_temp_variable = { mdt_most = mdt_w }
						set_temp_variable = { mdt_partner = THIS.id }
						set_temp_variable = { mdt_kind = 161 }
					}
				}
			}
		}
	}
}

# Both sides gain 1% influence in each other, and an embargo between them ends. That is part of both deals
MDAE_deal_effects = {
	var:mdt_partner = {
		set_temp_variable = { percent_change = 1 }
		set_temp_variable = { tag_index = ROOT.id }
		set_temp_variable = { influence_target = THIS.id }
		change_influence_percentage = yes
		ROOT = {
			set_temp_variable = { percent_change = 1 }
			set_temp_variable = { tag_index = PREV.id }
			set_temp_variable = { influence_target = THIS.id }
			change_influence_percentage = yes
			if = {
				limit = { has_dlc = "By Blood Alone" }
				if = {
					limit = { is_embargoing = PREV }
					break_embargo = PREV
				}
				if = {
					limit = { PREV = { is_embargoing = ROOT } }
					PREV = { break_embargo = ROOT }
				}
			}
		}
	}
}

# The treaty itself, exactly as in Millennium Dawn. Newer versions remember the partners in lists instead of flags
MDAE_sign_treaty = {
	add_political_power = -75
	var:mdt_partner = {
		set_country_flag = mutual_investment_treaty_@ROOT
		add_to_array = { investment_treaty_partners = ROOT }
		ROOT = {
			set_country_flag = mutual_investment_treaty_@PREV
			add_to_array = { investment_treaty_partners = PREV }
		}
		add_opinion_modifier = { target = ROOT modifier = mutual_investment_treaty_opinion }
		add_opinion_modifier = { target = ROOT modifier = mutual_investment_treaty_trade_opinion }
		reverse_add_opinion_modifier = { target = ROOT modifier = mutual_investment_treaty_opinion }
		reverse_add_opinion_modifier = { target = ROOT modifier = mutual_investment_treaty_trade_opinion }
		set_temp_variable = { remove_nation = 0 }
		set_temp_variable = { target_nation = THIS.id }
		set_temp_variable = { adding_nation = ROOT.id }
		change_permanent_investment_target = yes
		ROOT = {
			set_temp_variable = { target_nation = THIS.id }
			set_temp_variable = { adding_nation = PREV.id }
			change_permanent_investment_target = yes
		}
		log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: signed an investment treaty with [THIS.GetName]"
	}
	MDAE_deal_effects = yes
}

# The trade agreement, with Millennium Dawn's own effect
MDAE_sign_trade = {
	add_political_power = -75
	var:mdt_partner = {
		set_temp_variable = { remove_agreement = 0 }
		set_temp_variable = { receiver_nation = THIS.id }
		set_temp_variable = { sender_nation = ROOT.id }
		set_improved_trade_agreement = yes
		ROOT = {
			if = {
				limit = { original_tag = SIN }
				add_to_array = { SIN_singaporean_trade_agreement = PREV.id }
				SIN_calculate_singaporean_trade_agreements = yes
			}
		}
		log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: signed a trade agreement with [THIS.GetName]"
	}
	MDAE_deal_effects = yes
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
# Germany starts with too little money for one of the three departments that watch extremists. When a department collapses,
# the economy falls to a depression and corruption rises four levels. Millennium Dawn's AI pays in time, a player has to
# do it by hand in the BfV window. This keeps the cheapest budget that is safe, and lets go once the player changes one.
BFV="""
MDAE_ger_offices:
    if {original_tag = GER} & !flag(MDAE_no_laws) & {NOT = { has_completed_focus = GER_will_of_the_people }}:
"""+''.join(f"""        if GER_{d}_department_tier > 0 & !flag(MDAE_bfvoff_{d}):
            if v.bfv_{d} > 0 & v.bfv_{d} != GER_{d}_spending_level:
                set_country_flag = MDAE_bfvoff_{d}
            else:
                t.want := 2
                if GER_{d}_department_status > §bfvlow§:
                    t.want := 1
                if GER_{d}_department_status < 13:
                    t.want := 3
                if GER_{d}_department_status < 19 & GER_{d}_spending_level > 2:
                    t.want := 3
                if t.want != GER_{d}_spending_level:
                    GER_{d}_spending_level := t.want
                    GER_bfv_update_spending_ideas!
                v.bfv_{d} := t.want
""" for d in('islamist','rightwing','leftwing'))
WEEK='''
'''+('' if not P['wary'] else '''# The player named the year of a war. Inflation needs years to come down and weapon factories need years to be built,
# so the goal changes to army some years before. A window tells it, and there the war can wait one more year
MDAE_war_plan:
    if v.war_year > 0:
        t.x := v.war_year - g.year
        if t.x < 0 & {has_war = no}:
            # the year is over and there is peace: the army goal costs a lot of growth, so a window offers the goal from before
            if flag(MDAE_war_ready) & v.mode == 2:
                country_event = mdae.3
            v.war_year := 0
            clr_country_flag = MDAE_war_ready
        elif flag(MDAE_war_ready) & t.x > §wary§:
            # the player moved the war further away: back to the goal from before
            if v.mode == 2:
                v.mode := v.war_old
            clr_country_flag = MDAE_war_ready
        elif !flag(MDAE_war_ready) & t.x <= §wary§ & t.x >= 0 & v.mode != 2:
            v.war_old := v.mode
            v.mode := 2
            set_country_flag = MDAE_war_ready
            country_event = mdae.2
    # a serious war while the goal is fastest growth: military factories hardly work then, so the player is asked once in every war
    if {has_war = no}:
        clr_country_flag = MDAE_war_asked
    elif v.mode == 1 & !flag(MDAE_war_asked) & any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1}):
        set_country_flag = MDAE_war_asked
        country_event = mdae.1

''')+('' if not P['wsign'] else '''# The goal changes to army now. The war counts as planned for next year, so the window that offers the old goal back comes when it is over
MDAE_get_ready:
    v.war_old := v.mode
    v.mode := 2
    v.war_year := g.year + 1
    set_country_flag = MDAE_war_ready

# The two signs of a coming war that the game shows: another country justifies a war against us, or already has a reason for one.
# What the computer players plan stays hidden, and wars that a focus or an event starts give no sign at all
MDAE_war_signs:
    t.foe := 0
    t.foe_big := 0
    t.foe_new := 0
    every_other_country where any({is_justifying_wargoal_against = ROOT} | {has_wargoal_against = ROOT}) & !{has_war_with = ROOT}:
        t.foe := THIS.id
        if {strength_ratio = { tag = ROOT ratio > 0.5 }}:
            t.foe_big := THIS.id
            if !flag(MDAE_warned_@ROOT):
                t.foe_new := THIS.id
    if t.foe_big > 0:
        t.foe := t.foe_big
    # one window for every dangerous country, and again after two years if it still has its reason
    if t.foe_new > 0 & v.mode != 2:
        t.foe := t.foe_new
        var:mdt_foe:
            set_country_flag = { flag = MDAE_warned_@ROOT days = 730 value = 1 }
        v.foe := t.foe
        country_event = mdae.4
    v.foe := t.foe

''')+'''MDAE_weekly:
    if any(!hasvar(MDAE_version) | MDAE_version < 100):
        MDAE_upgrade!
    # a game that started with version 1.0 or 1.1 needs nothing else, only the new number
    if MDAE_version < 130:
        v.version := 130
        # the year of the plan now decides how much goes into factories first; the old normal value was far away
        t.x := g.year + §yplan§
        if v.end_year > t.x:
            v.end_year := t.x
'''+('''        # "civilian" was only "no military factories" then. Now this goal means much more, so the player chooses it anew
        if v.mode == 1:
            v.mode := 0
''' if P['dual'] else '')+('' if P['sats'] else '''        # version 1.1 could run a satellite program. It never paid off, so Millennium Dawn's own settings come back
        if flag(MDAE_space):
            MDAE_satellites_end!
        clr_country_flag = MDAE_no_sats
''')+'''    # a game that started with version 1.2 needs only the new number
    if MDAE_version < 140:
        v.version := 140
'''+('' if not P['wary'] else '''        v.war_year := 0
''')+('' if not P['rec'] else '''    # 1.4 only added the record of the game
    if MDAE_version < 150:
        v.version := 150
'''+('' if VT!='1.5' else '''    # 1.5 added the special decisions of countries and dockyards; nothing of the old data changes
    if MDAE_version < 160:
        v.version := 160
''')+'''''')+'''    v.week += 1
'''+('    MDAE_watch!\n' if P['crs'] else '' if not P['ask'] and not P['fleew'] and not P['endw'] else '''    # weeks since Millennium Dawn announced the financial collapse, which comes after 51
    if mission(bankruptcy_incoming_collapse):
        v.crash += 1
    else:
        v.crash := 0
''')+'''    t.moved := 0
    # the plan is over but the game goes on
    if g.year >= v.end_year:
        v.end_year += §yext§
        # ask again how long the game will go on
        clr_country_flag = MDAE_plan_set
'''+('' if not P['wary'] else '''    MDAE_war_plan!
''')+('' if not P['wsign'] else '''    MDAE_war_signs!
''')+'''    v.print_inc *= 0.97
    update_economic_cycle_cost!
    MDAE_count_traded!
    MDAE_treasury!
    MDAE_reactor_fuel!
    MDAE_policy!
    if !flag(MDAE_no_tricks):
        MDAE_lease!
'''+('        MDAE_project!\n' if P['proj'] else '')+'''    MDAE_read!
    v.civs_free := t.civs
    # numbers for the panel
    v.debt_pct := debt/t.gdp*100
    v.debt_year := debt_rate*5200/t.gdp
    v.army_pct := defence_breakdown_land*5200/t.gdp
    v.army_half := max(round(num_armies*0.5), 1)
'''+('' if not P['homeh'] else '''    v.tight := t.brake
''')+'''    v.year_floor := g.year + 5
    MDAE_fuel!
    if !flag(MDAE_no_build):
        MDAE_build!
'''+('''    # Millennium Dawn 2.1: workers go to buildings by priority
    if hasvar(office_priority) & hasvar(office_gdp_max) & !flag(MDAE_no_laws):
        MDAE_priorities!
''' if P['labor'] else '')+'''    MDAE_read!
    t.free_pp := political_power - v.keep_pp - v.goal_cost
    MDAE_research_slots!
    MDAE_influence_defense!
    MDAE_foreign_offers!
    MDAE_foreign_invest!
    MDAE_energy_sales!
'''+('    MDAE_satellites!\n' if P['sats'] else '')+('    MDAE_ger_offices!\n' if P['bfv'] else '')+''''''+('''    if !flag(MDAE_no_foreign):
        MDAE_un_aid!
''' if P['un'] else '')+'''
'''+(BFV if P['bfv'] else '')+'''
MDAE_monthly_report:
    MDAE_count_room!
    MDAE_market!
    # months left until a running revolt turns into a civil war (850 days)
    if mission(MD_incoming_revolt):
        v.revolt_left := max(v.revolt_left - 1, 1)
    else:
        v.revolt_left := 28
    v.growth := (gdp_total/max(v.gdp_last, 0.01) - 1)*100
'''+('' if not P['cgrow'] else '''    # the growth that can be relied on: that of the last year, but not when it was a single jump and the last half-year was slower
    v.quarter += 1
    if v.quarter >= 3:
        v.quarter := 0
        if v.gdp_q4 <= 0:
'''+''.join(f'            v.gdp_q{i} := gdp_total\n' for i in(1,2,3,4))+'''        t.x := (gdp_total/max(v.gdp_q4, 0.01) - 1)*100
        t.y := (gdp_total/max(v.gdp_q2, 0.01) - 1)*200
        v.trend := max(min(t.x, t.y), 0)
        v.gdp_q4 := v.gdp_q3
        v.gdp_q3 := v.gdp_q2
        v.gdp_q2 := v.gdp_q1
        v.gdp_q1 := gdp_total
''')+'''    v.months += 1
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
def _bk(N=('bankruptcy_default_on_debts','debt_default_concessions_to_the_imf','debt_default_political_concessions_to_biggest_influencer','debt_default_political_concessions_to_second_biggest_influencer')):
    from pdx import parse
    f=open(HERE+'md203/common/decisions/bankruptcy_decisions.txt',encoding='utf-8-sig').read();out=''
    for n in N:
        i=re.search(r'^\t'+n+r' = \{',f,re.M).start();i=f.index('complete_effect = {',i)+19;d=1;j=i
        while d:d+={'{':1,'}':-1}.get(f[j],0);j+=1
        b=[l[2:] for l in f[i:j-1].split('\n') if l.strip() and not l.strip().startswith(('log =','custom_effect_tooltip','#'))]
        out+=f'\t# {n}\n'+'\n'.join(b)+'\n'+('' if n=='bankruptcy_default_on_debts' else '\tadd_political_power = -25\n')
    return out
if P['fleew']:FOREIGN+='''
# Goes bankrupt without settling anything
MDAE_default_only = {
'''+_bk(('bankruptcy_default_on_debts',))+'''	ingame_update_setup = yes
}
'''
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
    if P['dtop']:
        _a='\tcheck_variable = { domestic_influence_amount > '+str(P['dinf'])+' }\n';assert t.count(_a)==1
        t=t.replace(_a,'''	# settling gives the biggest foreign influencer 15 points more. Nobody can make a puppet of a country below 81, or exploit it below 60
	OR = {
		check_variable = { domestic_influence_amount > '''+str(P['dinf'])+''' }
		check_variable = { influence_array_val^0 < '''+str(P['dtop'])+''' }
	}
''')
    if P['dcsh']:
        _a='\tinterest_rate_higher_than_15 = yes\n\ttreasury_lower_than_5 = yes\n';assert t.count(_a)==1
        t=t.replace(_a,'''	# only open to a nearly empty treasury: a little cash pays back debt first
	OR = {
		AND = {
			interest_rate_higher_than_15 = yes
			treasury_lower_than_5 = yes
		}
		AND = {
			check_variable = { interest_rate > 15.5 }
			check_variable = { treasury < MDAE_few_cash }
		}
	}
''')
    if P['imfl']:t+='''
# Millennium Dawn's own conditions for a cheap loan from the IMF
MDAE_can_loan = {
	is_full_state = yes
	has_added_tension_amount < 5
	interest_rate_lower_than_15 = yes
	gdp_per_capita_greater_than_5 = yes
	check_variable = { potential_expense > potential_income }
	NOT = { has_active_mission = cheap_loan_from_the_imf_mission }
	NOT = { has_country_flag = paused_debt_repayment }
	NOT = { has_country_flag = MDAE_x_loan }
	NOT = { has_idea = corruption_level_10 }
	NOT = { has_idea = corruption_level_09 }
	NOT = { has_idea = corruption_level_08 }
}
'''
    return t+vers.triggers(gen10g.renamed(),gen10i.renamed())
import re as _re
FOREIGN=_re.sub(r'§(\w+)§',lambda m:str(P[m[1]]) if m[1] in P else m[0],FOREIGN)
HEAD='''# Auto Economy for Millennium Dawn, version '''+VT+'''
# Every action pays the normal Political Power and money price. Buildings are ordered with
# instant_build = no, so they go through your construction queue and use your factories.
# Runs in country scope with ROOT = the same country.
'''
if P['nat']:
    import gen10m
    _a='        MDAE_try_staff!\n';assert POLICY.count(_a)==1;POLICY=POLICY.replace(_a,_a+'        if !flag(MDAE_no_nation):\n            MDAE_try_nation!\n')
    _a='    ingame_update_setup!\n    if t.done == 1:\n        v.last_action := v.goal';assert BUY.count(_a)==1;BUY=BUY.replace(_a,gen10m.BUY_NAT+_a)
PARTS=[START,WEEK,READ,TREASURY,REACTOR,POLICY,TRY_BIG]+([TRY_UN] if P['un'] else [])+[TRY_CALM,TRY_LAWS,TRY_LAW2,TRY_TAX]+([TRY_END] if P['endn'] else [])+[TRY_CASH,TRY_CURRENCY,TRY_SLOT,BUY,LEASE]+([PROJECT] if P['proj'] else [])+[FUEL,BUILD,PREP,SCAN,ORDER,TRACK,MONTH,EXTRAS]+FPARTS+[gen10g.research(),gen10i.part()]
def effects():
    return HEAD+'\n'+'\n'.join(build(p).strip('\n')+'\n' for p in PARTS+([gen10m.parts()] if P['nat'] else []))+FOREIGN+(gen10l.effects(VT) if P['rec'] else '')
def write(d):
    import os
    for s in('scripted_effects','scripted_triggers'):os.makedirs(d+'/common/'+s,exist_ok=True)
    open(d+'/common/scripted_effects/MDAE_effects.txt','w').write(effects())
    open(d+'/common/scripted_triggers/MDAE_triggers.txt','w').write(trig_text())
if __name__=='__main__':
    import sys
    write(sys.argv[1] if len(sys.argv)>1 else HERE+'build/mod');e=effects();print(len(e.split('\n')),'lines',len(e))
