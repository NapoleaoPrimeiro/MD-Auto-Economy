"""fcost.py BUILD TAG SEED YEARS [min=3] [marks] : weeks in which the country loses more than min % of its GDP at once, with the focus that ended, and the debt at the end of every year (player follows the panel)"""
import sys,json;sys.path.insert(0,'.')
import world,focusx,focpol
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};A=[a for a in sys.argv[1:] if '=' not in a and a!='marks'];b,t,s,y=A;mn=float(O.get('min',3))
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
if O.get('foc')!='wise':focpol.usepanel()
if 'marks' in sys.argv:
    import marks;marks.use()
import focussim;f0=focussim.Focus.event
def ev(F,i,fr,d=None):
    v=F.W.main.v;x=v.get('treasury',0)-v.get('debt',0);n=F.nev[i];r=f0(F,i,fr,d)
    if F.nev[i]!=n:
        z=v.get('treasury',0)-v.get('debt',0)-x
        if abs(z)>.02*v['gdp_total']:done.append(('EVENT '+i,round(z,2)))
    return r
focussim.Focus.event=ev
world.World.ADV=True;st=world.World.step_week;L=[None,0];N=json.load(open('data/focname.json')) if 0 else {}
FI=focusx.FX.finish if hasattr(focusx.FX,'finish') else None;done=[]
if FI:
    def fin(F,i,*p,**k):
        v=F.me.v;a=v.get('treasury',0)-v.get('debt',0);r=FI(F,i,*p,**k);z=v.get('treasury',0)-v.get('debt',0)-a
        if getattr(F,'events',True):done.append((i,round(z,2)))
        return r
    focusx.FX.finish=fin
def step(W,*p,**k):
    done.clear();r=st(W,*p,**k);v=W.main.v;n=v.get('treasury',0)-v.get('debt',0);g=v['gdp_total'];L[1]+=1
    if L[0] is not None and (n-L[0])*100/g<-mn:print('%.2f'%(2000+W.day/365),'GDP %.2f'%g,'lost %.2f = %.0f%% of GDP'%(n-L[0],(n-L[0])*100/g),'weekly',round(v.get('treasury_rate',0),3),done[-3:])
    elif done and done[-1][1]<-.01*g:print('%.2f'%(2000+W.day/365),'GDP %.2f'%g,'focus',done)
    L[0]=n
    if L[1]%52==0:print('   year',L[1]//52,'GDP %.2f'%g,'debt %.0f%%'%(100*v.get('debt',0)/g),'treasury %.2f'%v.get('treasury',0),'interest %.1f'%v.get('interest_rate',0),'balance %.1f%%'%(5200*v.get('treasury_rate',0)/g))
    return r
world.World.step_week=step;r=focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=True)
print([x for x in r['log']][:int(O.get('n',40))])
