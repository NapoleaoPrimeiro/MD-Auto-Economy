"""resw.py : worth of every kind of technology effect for the research order (techpol.py). Each is 'what 1.0 of it is worth in % of GDP per year'; numbers from techval3 (data/tv3.jsonl).
S = how the worth depends on the country (1 = the same everywhere)"""
import techpol
def farm(W):
    v=W.main.v;pr=max(v.get('overall_productivity',300),50)/max(1000,W.G.v.get('productivity_center',1000));return min(60.0,100*W.lvl(W.main,'agriculture_district')*25*pr/max(v['gdp_total'],.05)*max(.2,v.get('agriculture_district_manpower_fulfillment',1)))
def dry(W):return 1.0 if W.main.ex.get('fuel',0)<20000 else 0.0
def lack(W):          # how scarce workers are: 0 = one of four has no job, 1 = nobody left
    return max(0.0,min(1.0,1.25-5*W.main.v.get('total_unemployed_percentage_display',.1)))
# name: (effect names, normal worth, state function or None)
EF={'p':(('productivity_growth_modifier',),0.721,None),'a':(('agricolture_productivity_modifier',),0.152,farm),'s':(('production_speed_buildings_factor',),0.893,None),'l':(('global_building_slots_factor',),0.0654,None),'r':(('research_speed_factor',),2.38,None),
'e':(('energy_use_multiplier',),-1.04,None),'f':(('non_electric_fuel_consumption_modifier',),-.6,None),'h':(('pop_energy_use_multiplier',),-0.466,None),'o':(('offices_worker_requirement_modifier',),-0.94,None),'c':(('civ_facs_worker_requirement_modifier',),-.6,None),
'g':(('agriculture_district_worker_requirement_modifier',),-0.344,None),'x':(('local_resources_oil_factor',),0.38,None),'q':(('energy_use_modifier_offices',),-0.111,None),'m':(('monthly_population',),.35,None),'k':(('fossil_pp_energy_generation_modifier',),3.44,None),
'u':(('fuel_gain_factor',),0.577,None),'b':(('health_cost_multiplier_modifier',),-.35,None),'d':(('education_cost_multiplier_modifier',),-0.183,None),'v':(('renewable_energy_gain_multiplier',),0.0144,None),'j':(('police_cost_multiplier_modifier',),-0.0411,None),'n':(('nuclear_energy_generation_modifier',),0.114,None)}
UL={'infra':(('railway_system_02','railway_system_04','railway_system_05','railway_system_06'),0.0208),'net':(('internet_1','internet_2','internet_3','internet_4','internet_5'),0.0943),'ref':(('fuel_silos','fuel_efficiency2'),0.0946),'chip':(('microchip_production_1','microchip_production_2','microchip_production_3'),0.0596),'comp':(('composite_production_1','composite_production_2','composite_production_3'),0.0525)}
RF=['r_'+k for k in EF]+['u_'+k for k in UL]
def use(X={},ahead=.5,span=3.0,base=None):
    """X: name -> -1..1, the worth times span**x"""
    w={};b=base or {}
    for k,(E,n,f) in EF.items():
        z=b.get('r_'+k,n)*span**X.get('r_'+k,0.0)
        for e in E:w[e]=(lambda W,z=z,f=f:z*f(W)) if f else z
    uw={t:b.get('u_'+k,n)*span**X.get('u_'+k,0.0) for k,(L,n) in UL.items() for t in L}
    techpol.use(w,uw,ahead)
