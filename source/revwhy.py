"""revwhy.py BUILD TAGS SEEDS YEARS [events] : for every protest movement and revolt: which of Millennium Dawn's conditions for calm were not met"""
import sys,collections,json;sys.path.insert(0,'.')
import world,focusx,warm
from multiprocessing import Pool
L=(('bur','expected_adm_spending','bureau_law'),('pol','expected_police_spending','police_law'),('edu','expected_edu_spending','education_law'),('hea','expected_health_spending','health_law'),('soc','expected_welfare_spending','social_law'),('mil','expected_military_sp','military_law'))
def why(W):
    me=W.main;v=me.v;g=lambda k:v.get(k,0) or 0;I=me.ex['ideas'];o=[];cor=any(f'corruption_level_{k:02d}' in I for k in range(5,11));co=g('government_coalition_strength')<.3
    slump=next((x for x in('stagnation','recession','depression') if x in I),None);i=g('interest_rate')
    if co or i>8 or slump or cor:
        if slump:o.append(slump[:6])
        if i>=9:o.append('interest')
        for a,e,l in L:
            if g(e)>g(l):o.append(a+'%+d'%(g(e)-g(l)))
    el=W.trig([('has_elections','=','no')],W.consts)(world.Fr(me)) if hasattr(world,'Fr') else False
    if el or co or cor:
        if cor:o.append('corrupt')
        if W.stab(me)<=.2:o.append('stab<20')
        if me.ex.get('ws',1)<=.35:o.append('warsup')
        if not W.trig([('30_percent_government_popularity','=','yes')],W.consts)(world.Fr(me)):o.append('popul')
        if el:o.append('(no elections)')
    return o,round(i,1),round(g('protest_strength'))
def one(a):
    b,t,s,y,ev=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;st=world.World.step_week;Q=[];pv=[None]
    def step(W,*p,**k):
        m0=set(W.main.ex['missions']);r=st(W,*p,**k);m1=set(W.main.ex['missions'])
        for n,z in(('MD_incoming_protest_movement','M'),('MD_incoming_revolt','R')):
            if n in m1 and n not in m0:
                try:Q.append((round(2000+W.day/365,1),z,*why(W)))
                except Exception as e:Q.append((round(2000+W.day/365,1),z,[repr(e)[:80]],0,0))
        return r
    world.World.step_week=step;r=focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=ev);return t,s,Q
if __name__=='__main__':
    b,T,S,y=[a for a in sys.argv[1:] if a!='events'][:4];T=open(T).read().strip() if T.endswith('.txt') else T;warm.warm(mods=(focusx.SP+f'build/{b}/MD_Auto_Economy',));C=collections.Counter();nr=0
    with Pool(4,maxtasksperchild=1) as p:
        for t,s,Q in p.imap(one,[(b,t,s,y,'events' in sys.argv) for t in T.split(',') for s in S.split(',')]):
            if Q:print(t,s,' ; '.join(f'{d} {z} S{ps} i{i} '+','.join(o) for d,z,o,i,ps in Q)[:420])
            for d,z,o,i,ps in Q:
                if z=='R':nr+=1;C.update({x.split('+')[0] for x in o})
    print(nr,'revolts; not met at their start:',C.most_common())
