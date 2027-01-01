"""budget.py BUILD TAGS YEARS [mode=1] : where the money of a country goes, in % of GDP per year (no events, no focuses)"""
import sys;sys.path.insert(0,'.')
import run10,world
sys.modules['__main__'].Data=world.Data
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv if '=' in a);b,T,y=A[0],A[1].split(','),float(A[2])
K=['bureaucracy_gain','security_gain','education_gain','health_gain','welfare_gain','infra_gain','border_control_gain','united_nations_expenses','additional_expenses_rate','defence_breakdown_land','defence_breakdown_navy','defence_breakdown_airforce','equipment_operative_cost','energy_expenses','debt_rate','display_income','display_expense','treasury_rate','potential_income','int_investments','resource_cost','personnel_cost']
for tag in T:
    W=run10.World(run10.SP+O.get('root','md203'),tag);m=W.main
    if b!='none':
        run10.loadmod(W,f'build/{b}/MD_Auto_Economy');W.run('MDAE_enable',m)
        if 'mode' in O:m.v['MDAE_mode']=float(O['mode'])
    lm=[W.G.v['month']]
    def h(W):
        if b=='none':return
        if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
        W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
    for n in range(int(y*52)+1):
        W.step_week(h)
        if n in(0,26) or n%52==0:
            v=m.v;g=v['gdp_total'];print(tag,'week',n,'GDP %.2f'%g,'gdp/c %.1f'%v['gdp_per_capita'],'pop %.3f'%v.get('population_total',0),{k:round(v.get(k,0)*5200/g,2) for k in K if abs(v.get(k,0)*5200/g)>.05},'laws',[int(v.get(k,0)) for k in('bureau_law','police_law','education_law','health_law','social_law','military_law')],'taxes',v['corporate_tax_rate'],v['population_tax_rate'],'infl mult',round(W.mod(m,'inflation_cost_multiplier_modifier'),2))
