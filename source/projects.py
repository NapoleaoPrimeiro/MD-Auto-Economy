"""special projects of the civilian research facility, done by the player. PLAN = {name: year it is ready}. Used by cmp4.py (SETTINGS {"proj":{"chip":2005}})
A project needs one breakthrough (about 1.5 years) and rounds of 90 days: 'large' 10-15 % a round = 2 years, 'insane' 5-10 % = 3.3 years. Chips need the technology microprocessors when the work starts."""
MODS=dict(maglev=dict(country_productivity_growth_modifier=.30),water=dict(agricolture_productivity_modifier=.15),
drone=dict(agricolture_productivity_modifier=.15,agriculture_workers_modifier=-.15,monthly_population=.10))
PLANT=dict(chip=('microchip_production_1','microchip_plant'),comp=('composite_production_1','composite_plant'))
WORK=3.3
def apply(W,plan):
    me=W.main;d=2000+W.day/365;done=me.ex.setdefault('proj',{})
    if 'lab' in plan:
        # {"lab":[civilian factories free, projects in this order..]} : the player builds the facility (45,000 construction, first in the queue, 50 Political Power for the scientist) when that many factories
        # are free, waits 1.5 years for the breakthrough and then does one project after the other. While one runs its resources are missing (not modelled)
        T,*L=plan['lab'];HAVE=dict(chip='microchip_production_1',comp='composite_production_1')
        if done.get('lab') is None:
            if W.availciv(me)>=T:done['lab']=0.0;done['t0']=d;me.ex['pp']-=50
            else:return
        if done['lab']!='done':
            n=min(15,W.availciv(me));done['lab']+=n*W.R['base']*W.speed(me.ex.get('capital') or me.ex['states'][0],'nuclear_facility')*7
            W.main.v['treasury']-=0
            # the factories of the facility are missing for the other orders this week
            left=n*7*W.R['base']*W.speed(me.ex.get('capital') or me.ex['states'][0],'industrial_complex')
            for it in W.queue:
                q=min(left,max(it[2],0));it[2]-=q;left-=q
                if left<=0:break
            if done['lab']<45000:return
            done['lab']='done';done['free']=d+1.5;done['log']=[('lab',round(d,2))]
        if d<done['free']:return
        k=done.get('run')
        if k:
            plan={k:0};done[k]=0;done['run']=None;done['log'].append((k,round(d,2)))
        if not done.get('run'):
            for k2 in L:
                if done.get(k2)=='done' or k2==k:continue
                if k2 in HAVE and HAVE[k2] in me.ex['techs']:continue
                if k2=='chip' and 'microprocessors' not in me.ex['techs']:continue
                if k2=='maglev' and 'railway_system_05' not in me.ex['techs'] and me.ex.get('tag')!='CHI':continue
                done['run']=k2;done['free']=d+(WORK if k2 in('chip','comp') else 2.0);break
            else:done['free']=d+.25
        if k is None:return
    for k,y in plan.items():
        if done.get(k)=='done':continue
        if k=='chip' and 'microprocessors' not in me.ex['techs']:done[k]=d;continue        # not yet known: the work cannot start
        if k=='maglev' and 'railway_system_05' not in me.ex['techs'] and me.ex.get('tag')!='CHI':done[k]=d;continue
        ready=max(y,done.get(k,0)+(WORK if k=='chip' else 2.0)) if k in done and 'lab' not in done else y
        if d<ready:continue
        done[k]='done'
        if k in PLANT:
            t,b=PLANT[k];me.ex.setdefault('sp',set()).add('sp_'+b.split('_')[0]+'_production')   # Millennium Dawn allows the higher steps only after the project
            if t in me.ex['techs']:continue
            W.learn(me,t);s=me.ex.get('capital') or me.ex['states'][0];s.ex['b'][b]=max(1,s.ex['b'].get(b,0))
        else:
            e=dict(me.ex.get('extra') or {})
            for x,z in MODS[k].items():e[x]=e.get(x,0)+z
            me.ex['extra']=e
        W.mdirty=True
