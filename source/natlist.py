"""natlist.py [md203|md] : the decisions that only change the economy (white list of effects), one line each"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,collections,re,json;sys.path.insert(0,HERE)
import natdec
NEU={'log','set_temp_variable','set_country_flag','custom_effect_tooltip','clr_country_flag','newline','multiply_temp_variable','add_to_temp_variable','subtract_from_temp_variable','divide_temp_variable','prioritize','modifier','chance','array','tooltip','clear_variable','ingame_update_setup','unlock_decision_tooltip','set_global_flag','clr_global_flag','clamp_variable','clamp_temp_variable','value','var','min','max','set_state_flag','clr_state_flag','weight','seed','always','days','flag','has_country_flag','sound_effect','random_select_amount','round_variable','force_update_dynamic_modifier','update_gui','add_tooltip','play_song','custom_override_tooltip','if','count','amount','set_variable','add_to_variable','subtract_from_variable','multiply_variable','GRE_pay_or_defer','skip_payment','index','break','start','end','for_loop_effect','add_to_array','mark_focus_tree_layout_dirty','set_variable_to_random','set_temp_variable_to_random','building','size','add_days_mission_timeout','show_ideas_tooltip'}
ECO={'modify_treasury_effect','add_stability','add_ideas','add_timed_idea','remove_ideas','swap_ideas','add_building_construction','add_political_power','add_extra_state_shared_building_slots','add_resource','add_war_support','add_command_power','add_tech_bonus','add_dynamic_modifier','remove_dynamic_modifier','add_state_modifier','build_railway','flat_productivity_change_effect','decrease_corruption','one_random_industrial_complex','one_state_infrastructure','increase_policing_budget','modify_international_investment_effect','update_police_effectiveness','add_hydroelectric_energy_production_effect','add_research_slot','set_building_level','change_domestic_influence_percentage','add_manpower','army_experience','navy_experience','air_experience'}
ECO2=re.compile(r'random_|one_|two_|three_|increase_|decrease_|_construction|productivity|econom|gdp|debt|tax|treasury|budget|energy|change_\w+_opinion$|build|invest|expectance|employment|workers|resource|trade|interest')
SKIPF={'Cheat Decisions.txt','formable_nation_decisions.txt','Civil War Decisions.txt','International Recognition.txt','zombie_mode.txt','Internal Factions.txt','bankruptcy_decisions.txt','protests.txt','00_research_slot_decisions.txt','01_pmc_decisions.txt','00_cyberwarfare_decisions.txt','Country Flag Decisions.txt','corruption.txt','investments_decisions.txt','00_monetary_policy_decisions.txt','00_antarctica_decisions.txt','Influence Decisions.txt','99_mp_decisions.txt','99_lar_agent_recruitment_decisions.txt'}
def aionly(b):return any(k=='is_ai' and v=='yes' for k,_,v in b or [])
# decisions of the European Union and Mercosur whose effects sit in events or in loops over all members: what they mean for the country itself
EXTRA={'MER_request_mercosur_associate_membership':'add_ideas = BRA_idea_associate_states',
'MER_release_development_fund_round':'set_temp_variable = { treasury_change = -20 } modify_treasury_effect = yes add_timed_idea = { idea = MER_development_fund_round_modifier days = 180 }',
'MER_unasul_integrated_corridor_plan':'set_temp_variable = { treasury_change = -20 } modify_treasury_effect = yes add_timed_idea = { idea = MER_unasul_integrated_corridor_plan_modifier days = 180 }',
'MER_unasul_joint_health_improvement_project':'set_temp_variable = { treasury_change = -10 } modify_treasury_effect = yes NATMOD = { monthly_population = 0.02 }',
'MER_unasul_supply_chain_strengthening':'set_temp_variable = { treasury_change = -15 } modify_treasury_effect = yes NATMOD = { production_speed_industrial_complex_factor = 0.03 }',
'MER_unasul_joint_research_exchange_project':'set_temp_variable = { treasury_change = -20 } modify_treasury_effect = yes NATMOD = { research_speed_factor = 0.02 }',
'MER_request_unasul_membership':'NATMOD = { political_power_factor = global.MER_unasul_political_power_factor stability_factor = global.MER_unasul_member_state_stability_factor research_speed_factor = global.MER_unasul_research_speed_factor monthly_population = global.MER_unasul_monthly_population production_speed_industrial_complex_factor = global.MER_unasul_production_speed_industrial_complex_factor }',
'MER_request_mercosur_full_membership':'NATMOD = { productivity_growth_modifier = 0.01 political_power_factor = 0.02 stability_factor = 0.02 interest_rate_multiplier_modifier = -0.25 total_workforce_modifier = 0.02 }'   # what the three focuses before it give every member, less what an associate loses
,
'EU_join_the_euro_decision':'NATMOD = { economic_cycles_cost_factor = -0.5 consumer_goods_factor = -0.01 interest_rate_multiplier_modifier = -2 econ_cycle_upg_cost_multiplier_modifier = -0.5 }'}
def clean(root='md203',ev=False):
    O,C=natdec.load(root);R={};bad=collections.Counter()
    for n,t in EXTRA.items():
        if n in O:
            from pdx import parse
            d=dict(O[n]['d']);d['complete_effect']=parse(t);d['remove_effect']=[];R[n]=dict(d=d,eff=[],mod=O[n]['mod'])
    for n,x in O.items():
        if n in R:continue
        d=x['d']
        if d['_file'] in SKIPF or aionly(d.get('visible')) or aionly(d.get('available')) or n.startswith(('debug','cheat')):continue
        k=[a for a,_ in x['eff']];eco=[a for a in k if a in ECO or ECO2.search(a)];no=sorted({a for a in k if a not in NEU and a not in ECO and not ECO2.search(a)})
        if ev:no=[a for a in no if a!='country_event']
        if no or not(eco or x['mod']):
            if eco and len(no)==1:bad[no[0]]+=1
            continue
        R[n]=x
    return R,bad
if __name__=='__main__':
    r=sys.argv[1] if len(sys.argv)>1 else 'md203'
    for ev in(False,True):
        R,bad=clean(r,ev);print('with events' if ev else 'no events',len(R),collections.Counter(x['d']['_file'] for x in R.values()).most_common(70));print('blocked by one thing only:',bad.most_common(40))
