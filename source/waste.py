"""waste.py YEARS TAGFILE|all OUT MODDIR : what every country wastes while the mod plays it (means over the years after the first)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,time
sys.path.insert(0,HERE)
from multiprocessing import Pool
def one(a):
    tag,yrs,mod=a;import run10,world;sys.modules['__main__'].Data=world.Data
    try:
        W=run10.World(run10.SP+'md203',tag);W.AUTOIMPORT=False;W.HANDOIL=False;run10.loadmod(W,mod);m=W.main;W.run('MDAE_enable',m);lm=[W.G.v['month']];g0=m.v['gdp_total'];S={};k=0;yr=[]
        def h(W):
            if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
            W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
        def add(n,x):S[n]=S.get(n,0)+x
        for n in range(int(yrs*52.143)):
            W.step_week(h);v=m.v;g=max(v['gdp_total'],.01)
            if (n+1)%52==0:yr.append(round(v['gdp_total']/g0,3))
            if n<52:continue
            k+=1;civ=W.E['num_of_civilian_factories'](m) if callable(W.E.get('num_of_civilian_factories')) else 0
            free=v.get('MDAE_civs_free',0);q=v.get('MDAE_open',0)+v.get('MDAE_open_power',0)
            add('cash',100*max(v['treasury'],0)/g);add('debt',100*v.get('debt',0)/g);add('int',v['interest_rate']);add('unemp',100*v.get('total_unemployed_percentage_display',0));add('jobs_open',100*(1-min(v.get('offices_manpower_fulfillment',1),v.get('civilian_factories_manpower_fulfillment',1),v.get('microchip_plant_manpower_fulfillment',1),v.get('internet_stations_manpower_fulfillment',1))))
            add('pp',m.ex['pp']);add('free',free);add('lost',free if q<1 else 0);add('nofac',free<1);add('dark',v.get('energy_difference_variable',0)<0);add('stab',100*W.stab(m));add('slots',v.get('MDAE_free',0));add('ctax',v['corporate_tax_rate']);add('ptax',v['population_tax_rate']);add('leased',v.get('leased_factories',0));add('goods',v.get('MDAE_goods',0))
        p=dict(getattr(W,'prot',{}));r={n:round(x/max(k,1),2) for n,x in S.items()}
        return dict(tag=tag,x=round(m.v['gdp_total']/g0,3),g0=round(g0,1),pc=round(m.v['gdp_per_capita'],1),yr=yr,wars=p.get('civil wars',0),rev=p.get('revolts',0),dry=m.ex.get('ndry',0),end=dict(cash=round(100*m.v['treasury']/m.v['gdp_total']),debt=round(100*m.v.get('debt',0)/m.v['gdp_total']),pp=round(m.ex['pp']),leased=m.v.get('leased_factories',0)),**r)
    except Exception:
        import traceback;return dict(tag=tag,err=traceback.format_exc()[-300:])
if __name__=='__main__':
    t=time.time();SP=HERE;G=json.load(open(SP+'gdp0.json'));T=list(G) if sys.argv[2]=='all' else open(sys.argv[2]).read().strip().split(',')
    with Pool(4,maxtasksperchild=8) as p,open(sys.argv[3],'w') as f:
        for r in p.imap_unordered(one,[(g,float(sys.argv[1]),sys.argv[4]) for g in sorted(T,key=lambda t:-G[t][0])],1):f.write(json.dumps(r)+'\n');f.flush()
    print('time',round(time.time()-t))
