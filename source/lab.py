"""lab.py BUILD TAG SEED YEARS [every=1] [events] : the labour side - unemployment, how full each kind of building is, its number, productivity, GDP growth a year"""
import sys;sys.path.insert(0,'.')
import world,focusx,warm
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};b,t,s,y=[a for a in sys.argv[1:] if '=' not in a and a!='events'][:4];E=float(O.get('every',1))
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;st=world.World.step_week;n=[0];G=[0]
B=(('industrial_complex','civilian_factories_manpower_fulfillment'),('offices','offices_manpower_fulfillment'),('agriculture_district','agriculture_district_manpower_fulfillment'),('microchip_plant','microchip_plant_manpower_fulfillment'),('composite_plant','composite_plant_manpower_fulfillment'),('synthetic_refinery','synthetic_refinery_manpower_fulfillment'),('internet_station','internet_stations_manpower_fulfillment'),('rail_terminal','rail_terminal_manpower_fulfillment'),('fossil_powerplant','fossil_powerplants_manpower_fulfillment'))
print(b,t,'year  gdp  growth  prod  gdpc unempl workforce | number(full%) '+' '.join(x[:7] for x,_ in B)+' health bureau | wreq')
def step(W,*p,**k):
    r=st(W,*p,**k);n[0]+=1
    if n[0]%round(E*52.143)==0:
        m=W.main;v=m.v;f=lambda k:v.get(k,0) or 0;g=v['gdp_total']
        print('%.0f %7.0f %+5.1f%% %5.0f %6.1f %.3f %7.2f | '%(2000+n[0]/52.143,g,100*(g/G[0]-1) if G[0] else 0,f('overall_productivity'),f('gdp_per_capita'),f('total_unemployed_percentage_display'),f('workforce_total_display'))+' '.join('%d(%.0f)'%(W.lvl(m,x),100*f(z)) for x,z in B)+' %.0f %.0f | %.2f %.2f'%(100*f('healthcare_manpower_fulfillment'),100*f('bureaucracy_manpower_fulfillment'),W.mod(m,'buildings_worker_requirement_modifier'),W.mod(m,'offices_worker_requirement_modifier')));G[0]=g;sys.stdout.flush()
    return r
world.World.step_week=step;warm.warm(focusx.SP+'md203',mods=(focusx.SP+f'build/{b}/MD_Auto_Economy',))
focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events='events' in sys.argv,root='md203')
