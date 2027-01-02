"""Part L: the record of the game. The mod writes what happens into the game's own log (logs/game.log), SAVE_LOGS.bat puts it into a folder of its own.
Lines:  MDAEREC;kind;game;TAG;year;month;week;name=value;...   kinds: G the game, W every week, M1..M7 every month, C every country once a year"""
# name in the log : (value in the game, 1 = also for every country)
def idea(name,L,start=0,other=0):
    """a law as a number: the place of the idea in the list"""
    s=f'\tset_temp_variable = {{ mdr_{name} = {other} }}\n'
    for i,x in enumerate(L,start):s+=f'\tif = {{\n\t\tlimit = {{ has_idea = {x} }}\n\t\tset_temp_variable = {{ mdr_{name} = {i} }}\n\t}}\n'
    return s
def flags(name,L):
    """yes/no answers as one number: 1, 2, 4, 8 .."""
    s=f'\tset_temp_variable = {{ mdr_{name} = 0 }}\n'
    for i,x in enumerate(L):s+=f'\tif = {{\n\t\tlimit = {{ {x} }}\n\t\tadd_to_temp_variable = {{ mdr_{name} = {2**i} }}\n\t}}\n'
    return s
CYC=['depression','recession','stagnation','stable_growth','fast_growth','economic_boom']
COR=[f'corruption_level_{i:02}' for i in range(1,11)]
TRADE=['md_closed_economy','consumption_economy','semi_consumption_economy','mixed_economy','export_economy','globalized_trade_economy']
WORK=['comprehensive_regulations','strong_regulations','standard_regulations','light_regulations','minimal_regulations']
MINE=['full_environmental_protections','partial_environmental_protections','balanced_protections','economic_motivated_mining','strip_mining']
CARE=['fully_nationalized_healthcare','partially_nationalized_healthcare','partially_privatized_healthcare','fully_privatized_healthcare']
STATE=['has_war = yes','is_subject = yes','has_capitulated = yes','has_active_mission = bankruptcy_incoming_collapse','has_active_mission = debt_default_main_mission','has_active_mission = cheap_loan_from_the_imf_mission',
       'has_active_mission = MD_incoming_protest_movement','has_active_mission = MD_incoming_revolt','has_civil_war = yes']
OFF=['has_country_flag = MDAE_enabled']+['has_country_flag = MDAE_no_'+k for k in('build','taxes','laws','tricks','trade','foreign','peace')]+['has_country_flag = MDAE_war_ready']
V=dict(
 W=[('gdp','gdp_total'),('tre','treasury'),('rate','treasury_rate'),('debt','debt'),('int','interest_rate'),('infl','inflation_rate_var'),('pp','political_power'),('stab','stability'),('avail','num_of_available_civilian_factories'),('fuel','fuel_ratio'),
    ('open','MDAE_open'),('free','MDAE_free'),('goal','MDAE_goal'),('danger','MDAE_tight'),('mode','MDAE_mode'),('state',None)],
 M1=[('gdp','gdp_total'),('pc','gdp_per_capita'),('pop','population_total_m'),('prod','overall_productivity'),('debt','debt'),('tre','treasury'),('rate','treasury_rate'),('inc','potential_income'),('exp','potential_expense'),('int','interest_rate'),('infl','inflation_rate_var'),('curr','currency_strength')],
 M2=[('pt','population_tax_rate'),('ct','corporate_tax_rate'),('ptax','population_tax'),('ctax','corporate_tax'),('inv','int_investments'),('invr','int_investments_rate'),('debtr','debt_rate'),('army','defence_breakdown_land'),('navy','defence_breakdown_navy'),('air','defence_breakdown_airforce'),('cgp','actual_consumer_goods_percent_display'),('cb','cb_policy_rate')],
 M3=[('civ','industrial_complex_total'),('mil','military_factory_total'),('dock','naval_factory_total'),('off','office_park_total'),('agr','agriculture_district_total'),('chip','microchip_plant_total'),('comp','composite_plant_total'),('ref','synthetic_refinery_total'),('net','internet_station_total'),('efos','fossil_pp_energy_generation'),('enuc','nuclear_energy_generation'),('ehyd','hydroelectric_energy_generation')],
 M4=[('civn','num_of_civilian_factories'),('avail','num_of_available_civilian_factories'),('miln','num_of_military_factories'),('dockn','num_of_naval_factories'),('free','MDAE_free'),('open','MDAE_open'),('leased','MDAE_leased'),('esum','energy_sum'),('euse','energy_consumption'),('ebal','energy_balance'),('oil','resource@oil'),('fuel','fuel_ratio')],
 M5=[('stab','stability'),('ws','has_war_support'),('pp','political_power'),('ppd','political_power_daily'),('un','total_unemployed_percentage_display'),('work','average_worker_fulfillment'),('spd','modifier@production_speed_buildings_factor'),('cg','modifier@consumer_goods_factor'),('grow','modifier@productivity_growth_modifier'),('dom','domestic_influence_amount'),('armies','num_armies'),('slots','amount_research_slots')],
 M6=[('cyc',None),('cor',None),('trade',None),('law',None),('mine',None),('care',None),('bur','bureau_law'),('pol','police_law'),('edu','education_law'),('hea','health_law'),('soc','social_law'),('milb','military_law')],
 M7=[('ver','MDAE_version'),('mode','MDAE_mode'),('on',None),('state',None),('goal','MDAE_goal'),('cost','MDAE_goal_cost'),('trend','MDAE_trend'),('danger','MDAE_tight'),('end','MDAE_end_year'),('war','MDAE_war_year'),('keep','MDAE_keep_pp'),('threat','global.threat')],
 C=[('gdp','gdp_total'),('pc','gdp_per_capita'),('prod','overall_productivity'),('debt','debt'),('int','interest_rate'),('civ','num_of_civilian_factories'),('mil','num_of_military_factories'),('off','office_park_total'),('stab','stability'),('pt','population_tax_rate'),('ct','corporate_tax_rate'),('state',None),('ai',None)])
HAND=dict(cyc=idea('cyc',CYC,0,-1),cor=idea('cor',COR,1),trade=idea('trade',TRADE,1),law=idea('law',WORK,1),mine=idea('mine',MINE,1),care=idea('care',CARE,1),state=flags('state',STATE),on=flags('on',OFF),
 ai='\tset_temp_variable = { mdr_ai = 0 }\n\tif = {\n\t\tlimit = { is_ai = yes }\n\t\tset_temp_variable = { mdr_ai = 1 }\n\t}\n')
def line(k,game='[?MDAE_game|0]'):
    s='';t=''
    for n,x in V[k]:
        s+=HAND[n] if x is None else f'\tset_temp_variable = {{ mdr_{n} = {x} }}\n';t+=f';{n}=[?mdr_{n}|3]'
    return s+f'\tlog = "MDAEREC;{k};{game};[THIS.GetTag];[?global.year|0];[?global.month|0];[?MDAE_week|0]{t}"\n'
def effects(ver):
    return '''
# The record of the game: numbers for the file logs/game.log. It reads and writes, and changes nothing in the country.
# Every game gets a number, so that the days you play the same save end up in the same folder
MDAE_record_game = {
	if = {
		limit = { NOT = { check_variable = { MDAE_game > 0 } } }
		set_variable_to_random = { var = MDAE_game min = 100 max = 999 integer = yes }
	}
	log = "MDAEREC;G;[?MDAE_game|0];[THIS.GetTag];[?global.year|0];[?global.month|0];[?MDAE_week|0];version='''+ver+''';start=[?MDAE_start_year|0];startgdp=[?MDAE_start_gdp|3];name=[THIS.GetName]"
}

MDAE_record_week = {
	if = {
		limit = { NOT = { check_variable = { MDAE_game > 0 } } }
		MDAE_record_game = yes
	}
'''+line('W')+'''}

MDAE_record_month = {
	MDAE_record_game = yes
'''+''.join(line(k) for k in V if k[0]=='M')+'''	# all countries once a year, written by one player only
	if = {
		limit = { NOT = { check_variable = { global.MDAE_world_year = global.year } } }
		set_global_variable
		every_country = { MDAE_record_country = yes }
	}
}

MDAE_record_country = {
'''.replace('\t\tset_global_variable\n','\t\tset_variable = { global.MDAE_world_year = global.year }\n')+line('C','0')+'''}
'''
ON_WEEK='''			# the record runs for every human player, also while the automation is off
			if = {
				limit = {
					is_ai = no
					NOT = { has_country_flag = MDAE_no_record }
				}
				MDAE_record_week = yes
			}
'''
ON_MONTH=ON_WEEK.replace('MDAE_record_week','MDAE_record_month')
