"""euro.py OUT YEARS TAGS SEEDS BUILD : the same game without and with the euro, taken the first week in which Millennium Dawn allows it (the country is made a member of the European Union in both)"""
import sys,json,world,focusx,focpol
from multiprocessing import Pool
from cmp4 import *
def one(a):
    arm,t,s,y,b=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);focusx.WSEED=True;world.World.ADV=True;focpol.ANYSEED=s;focpol.usepanel(True)
    st=world.World.step_week;n=[0];Y=[];when=[0]
    def step(W,*p,**k):
        r=st(W,*p,**k);n[0]+=1;me=W.main;v=me.v
        if n[0]==26 and 'EU_member' not in me.ex['ideas']:W.run_block(world.parse('add_ideas = EU_member'),me) if hasattr(W,'run_block') else me.ex['ideas'].add('EU_member');W.mdirty=True
        if arm=='euro' and not when[0] and n[0]>30 and 'euro' not in me.ex['ideas'] and v.get('interest_rate',9)<3.5 and v.get('gdp_per_capita',0)>10 and me.ex['ideas']&{'corruption_level_0%d'%i for i in range(1,6)} and me.ex['ideas']&{'stable_growth','fast_growth','economic_boom'} and me.ex['pp']>100:
            W.tmp.clear();W.run('joining_the_euro',me)
            if 'euro' not in me.ex['ideas']:me.ex['ideas'].add('euro')
            me.ex['pp']-=100;when[0]=n[0]/52;W.mdirty=True
        if n[0]%52==0:Y.append([round(v['gdp_total'],2),round(v.get('debt',0)/v['gdp_total'],3),round(v.get('interest_rate',0),1)])
        return r
    world.World.step_week=step
    try:focusx.play(t,y,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=s,events=True);return dict(m=arm,t=t,s=s,Y=Y,when=when[0])
    except Exception:
        import traceback;return dict(m=arm,t=t,s=s,err=traceback.format_exc()[-500:])
if __name__=='__main__':
    import math,statistics as S
    out,y,T,SD,b=sys.argv[1:6];R=[]
    with Pool(4,maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,[(m,t,int(s),float(y),b) for t in T.split(',') for s in SD.split(',') for m in('own','euro')],1):R.append(r);open(out,'a').write(json.dumps(r)+'\n')
    D={(r['m'],r['t'],r['s']):r for r in R};L=[]
    for (m,t,s),r in sorted(D.items()):
        if m=='own':continue
        o=D['own',t,s]
        if 'err' in r or 'err' in o:print(t,s,'ERR',r.get('err',o.get('err')));continue
        d=100*math.log(r['Y'][-1][0]/o['Y'][-1][0]);print(t,s,'joined after',round(r['when'],1),f'GDP {o["Y"][-1][0]:.0f} -> {r["Y"][-1][0]:.0f} {d:+.1f}%','debt',o['Y'][-1][1],r['Y'][-1][1]);L+=[d] if r['when'] else []
    if L:print('mean',round(S.mean(L),2),'middle',round(S.median(L),2),'games',len(L))
