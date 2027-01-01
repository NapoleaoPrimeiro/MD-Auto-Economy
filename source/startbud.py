"""startbud.py OUT : the budget of every country in the first week of the game, without the mod"""
import sys,json,os;sys.path.insert(0,'.')
import world,run10
from multiprocessing import Pool
def one(t):
    sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE)
    try:
        W=run10.World(run10.SP+'md203',t,seed=1);W.AUTOIMPORT=False;W.HANDOIL=False;W.step_week();v=W.main.v;g=v['gdp_total'];f=lambda k:round(5200*v.get(k,0)/g,1)
        return t,dict(gdp=round(g,1),pc=round(v.get('gdp_per_capita',0),2),inc=f('display_income'),exp=f('display_expense'),bal=f('treasury_rate'),adm=f('bureaucracy_gain'),pol=f('police_gain'),bor=f('border_control_gain'),edu=f('education_gain'),hea=f('health_gain'),soc=f('social_gain'),mil=f('defence_gain'),land=f('defence_breakdown_land'),debt=f('debt_rate'),mod=round(v.get('common_money_modifier',0),2),tre=round(100*v.get('treasury',0)/g,1),dr=round(100*v.get('debt',0)/g),laws=[int(v.get(k,0)) for k in('bureau_law','police_law','migration_law','education_law','health_law','social_law','military_law')])
    except Exception as e:return t,dict(err=str(e)[:200])
if __name__=='__main__':
    T=open('all231.txt').read().replace('\n','').replace(' ','').split(',')
    import warm;warm.warm()
    with Pool(4,maxtasksperchild=8) as p:R=p.map(one,T,4)
    json.dump(R,open(sys.argv[1],'w'));print(len(R),'errors',[r for r in R if 'err' in r[1]][:3])
