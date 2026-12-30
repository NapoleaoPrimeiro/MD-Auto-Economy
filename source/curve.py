"""curve.py YEARS TAGFILE OUT NAME=MODDIR ... : GDP of every year for several builds (one json line per country and build)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,time
sys.path.insert(0,HERE)
from multiprocessing import Pool
def one(a):
    tag,yrs,name,mod=a;import run10,world;sys.modules['__main__'].Data=world.Data
    try:
        W=run10.World(run10.SP+__import__('os').environ.get('MDROOT','md203'),tag);W.AUTOIMPORT=False;W.HANDOIL=False
        run10.loadmod(W,mod);m=W.main;W.run('MDAE_enable',m);lm=[W.G.v['month']];g0=m.v['gdp_total'];dark=0
        def h(W):
            if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
            W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
        g=[]
        for n in range(int(yrs*52)):
            W.step_week(h);dark+=m.v.get('energy_difference_variable',0)<0
            if (n+1)%26==0:g.append(round(m.v['gdp_total']/g0,4))
        p=dict(getattr(W,'prot',{}));return dict(tag=tag,b=name,g=g,g0=g0,dark=dark,wars=p.get('civil wars',0),rev=p.get('revolts',0),dry=m.ex.get('ndry',0))
    except Exception:
        import traceback;return dict(tag=tag,b=name,err=traceback.format_exc()[-300:])
if __name__=='__main__':
    t=time.time();G=json.load(open(HERE+'gdp0.json'));T=open(sys.argv[2]).read().strip().split(',')
    J=[(g,float(sys.argv[1]),*a.split('=',1)) for g in sorted(T,key=lambda t:-G[t][0]) for a in sys.argv[4:]]
    with Pool(4,maxtasksperchild=8) as p,open(sys.argv[3],'a') as f:
        for r in p.imap_unordered(one,J,1):f.write(json.dumps(r)+'\n');f.flush()
    print('time',round(time.time()-t))
