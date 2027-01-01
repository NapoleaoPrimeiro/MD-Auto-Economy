"""evtrace.py BUILD TAG SEED YEARS [quiet] : every event that reaches the player, the answer, and money, GDP, stability and factories just before and four weeks after"""
import sys;sys.path.insert(0,'.')
import world,focusx,focussim
b,t,s,y=sys.argv[1:5];ev='quiet' not in sys.argv
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;H=[];K=[None];E=[]
st=world.World.step_week
def snap(W):
    v=W.main.v;return dict(d=2000+W.day/365,gdp=v['gdp_total'],debt=v.get('debt',0),tre=v.get('treasury',0),rate=v.get('treasury_rate',0),stab=W.stab(W.main),civ=W.lvl(W.main,'industrial_complex'),off=W.lvl(W.main,'offices'),pp=W.main.ex['pp'],intr=v.get('interest_rate',0),un=v.get('total_unemployed_percentage_display',0))
def step(W,*p,**k):K[0]=W;H.append(snap(W));return st(W,*p,**k)
world.World.step_week=step
f0=focussim.Focus.event;import collections
KEY=('treasury','debt','int_investments','corruption','gdp_total','overall_productivity','productivity','population_tax_rate','corporate_tax_rate')
def ideas(W):return set(W.main.ex['ideas'])
def ev(F,i,fr,d=None):
    W=F.W
    if d and any(k in d for k in('days','months','hours','random_days')):return f0(F,i,fr,d)
    v=W.main.v;a={k:v.get(k,0) for k in KEY};a['pp']=W.main.ex['pp'];ia=ideas(W);da=dict(W.main.ex['dyn']) if isinstance(W.main.ex['dyn'],dict) else {};ba=collections.Counter();n0=F.nev[i]
    for s in W.main.ex['states']:ba.update({k:x for k,x in s.ex['b'].items() if x})
    va=dict(v);r=f0(F,i,fr,d)
    if F.nev[i]==n0:return r
    b={k:v.get(k,0) for k in KEY};b['pp']=W.main.ex['pp'];bb=collections.Counter()
    for s in W.main.ex['states']:bb.update({k:x for k,x in s.ex['b'].items() if x})
    o=[f'{k}{b[k]-a[k]:+.2f}' for k in b if abs(b[k]-a[k])>.005];ib=ideas(W);o+=['+'+x for x in ib-ia]+['-'+x for x in ia-ib]+[f'{k}{bb[k]-ba[k]:+d}' for k in set(bb)|set(ba) if bb[k]!=ba[k]]
    o+=[f'{k}:{va.get(k,0):.2f}>{v[k]:.2f}' for k in v if k not in KEY and isinstance(v[k],float) and abs(v[k]-va.get(k,0))>.001 and not k.startswith('MDAE')][:8]
    E.append((2000+W.day/365,i,o));return r
focussim.Focus.event=ev
r=focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=ev is not None and 'quiet' not in sys.argv)
C=collections.Counter(e[1] for e in E);print(len(E),'events;',C.most_common(25))
j=0
for h in H[::26]:
    while j<len(E) and E[j][0]<=h['d']:
        if len(E[j][2]) or C[E[j][1]]<4:print('   %.2f %s %s'%(E[j][0],E[j][1],' '.join(E[j][2])[:230]))
        j+=1
    print('%.2f GDP %.0f debt %.0f treasury %.1f rate %.2f stability %.2f civs %d offices %d pp %d interest %.0f unemployed %.2f'%tuple(h.values()))
