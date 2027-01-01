"""leasechk.py BUILD TAG WEEKS: does MD's own code charge what the mod expects for a leased factory?"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import world,focusx
b,t,N=sys.argv[1],sys.argv[2],int(sys.argv[3])
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
import focpol,marks;focpol.ANYSEED=952;focpol.usepanel(False);M=json.load(open('data/mi.json'));marks.use(M.get('more'),M.get('farm'),M.get('fix'),M.get('port'),M.get('ppa'));world.World.ADV=True
st=world.World.step_week;n=[0]
def step(W,*p,**k):
    r=st(W,*p,**k);n[0]+=1;v=W.main.v;L=v.get('leased_factories',0)
    if n[0]%8==0 and L:
        I=1+W.mod(W.main,'inflation_cost_multiplier_modifier');g=v['gdp_per_capita'];c=v.get('lease_factories_cumulative_cost',0)
        print('week',n[0],'leased',L,'cumulative',c,'I %.2f'%I,'displayed',round(v.get('lease_civilian_factories_cost_display',0),4),'mod expects',round(c*(0.1*I+g*0.001),4),'with the last multiplier',round(c*(0.1*I+g*0.001)*I,4),'all additional expenses',round(v.get('additional_expenses_rate',0),4),'gdp',round(v['gdp_total'],1))
    return r
world.World.step_week=step
focusx.play(t,N/52,'wise',mod=focusx.SP+'build/'+b+'/MD_Auto_Economy',seed=952,events=True)
