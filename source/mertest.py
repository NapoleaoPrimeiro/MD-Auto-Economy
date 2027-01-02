"""mertest.py TAGS BUILD YEARS : does the mod ask for membership of Mercosur once Brazil's focuses allow it?"""
import sys,focusx,focpol,world
T,b,y=sys.argv[1].split(','),sys.argv[2],float(sys.argv[3])
from multiprocessing import Pool
def go(t):
    focusx.WSEED=True;world.World.R=dict(world.RULE);world.World.ADV=True;focpol.usepanel(True);n=[0];keep={};L=[]
    st=world.World.step_week
    def s(W,*p,**k):
        keep['W']=W;n[0]+=1
        if n[0]==20:   # the simulator starts only one country, so Brazil gets its place by hand
            A=W.G.arr;b=next(x for x in A['mercosur_potential'] if getattr(x,'tag','')=='BRA');A['mercosur_member_state'].append(b);b.ex.setdefault('dyn',{})
            # the two hidden events that carry the result of a request: run their own text
            import pathlib;from pdx import parse
            ev={dict((a,z) for a,_,z in b)['id']:dict((a,z) for a,_,z in b) for k,_,b in parse(pathlib.Path('md203/events/mercosur.txt').read_text(encoding='utf-8-sig')) if k=='country_event'}
            for i in('mercosur.104','mercosur.92'):
                b=[x for x in ev[i]['immediate'] if x[0]!='for_each_scope_loop' and x[0]!='country_event'];h=W.eff(b,W.consts);W.evhook[i]=lambda f,h=h:(h(f),setattr(W,'mdirty',True))
        if n[0]==60:W.G.flags.__setitem__('MER_mercosur_requests_enabled',(1.0,9e9))
        if n[0]==120:W.G.flags.__setitem__('MER_mercosur_full_membership_enabled',(1.0,9e9))
        r=st(W,*p,**k);me=W.main
        for x in('BRA_idea_associate_states',):
            if x in me.ex['ideas'] and x not in L:L.extend([x,n[0]])
        return r
    world.World.step_week=s
    r=focusx.play(t,y,'wise',mod=f'{focusx.SP}build/{b}/MD_Auto_Economy',seed=1,events=True);W=keep['W'];me=W.main
    return t,round(r['gdp'][-1]),L,{k:v for k,v in (W.facn or {}).items() if 'MER' in k},{k:v for k,v in W.warn.items() if 'MER' in k or 'mercosur' in k},[k for k in me.ex if 'dyn' in k][:3],me.v.get('mercosur_member_state_productivity_growth_modifier')
if __name__=='__main__':
    with Pool(2) as p:
        for x in p.imap(go,T):print(*x)
