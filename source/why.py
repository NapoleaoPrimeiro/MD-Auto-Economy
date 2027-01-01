"""why.py BUILD TAG SEED YEARS [every=13] [plan] : one game with the panel player; money of the country over time (billions a week), and what the mod did"""
import sys,json,collections
sys.path.insert(0,'.')
import world,focusx;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);focusx.WSEED=True
import focpol,marks
b,t,s,y=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]);E=next((int(a[6:]) for a in sys.argv if a.startswith('every=')),13);ROOT=next((a[5:] for a in sys.argv if a.startswith('root=')),'md203')
focpol.ANYSEED=s;focpol.usepanel(False);marks.use();world.World.ADV=True
st=world.World.step_week;n=[0]
KEYS=None
def step(W,*p,**k):
    global KEYS
    r=st(W,*p,**k);n[0]+=1;v=W.main.v
    if n[0]==1:
        KEYS=sorted(k for k,x in v.items() if isinstance(x,(int,float)) and ('rate' in k or 'expense' in k or 'income' in k) and abs(x)>1e-6);print('keys',len(KEYS),KEYS[:120])
    if n[0]==1 or n[0]%E==0:
        m='!' if 'bankruptcy_incoming_collapse' in W.main.ex['missions'] else ' '
        print(f"{n[0]/52.14:5.1f}{m} gdp {v['gdp_total']:8.2f} debt {v.get('debt',0)/v['gdp_total']:5.2f} int {v.get('interest_rate',0):5.1f} cash {v.get('treasury',0):6.2f} inc {v.get('potential_income',0):7.4f} exp {v.get('potential_expense',0):7.4f} debtr {v.get('debt_rate',0):7.4f} rate {v.get('treasury_rate',0):7.4f} pp {W.main.ex['pp']:4.0f} civ {v.get('num_of_civilian_factories',0) or 0:.0f} stab {W.stab(W.main):.2f} infl {v.get('inflation_rate_var',0):.2f} bk {dict(W.bkn or {})}")
    return r
world.World.step_week=step
r=focusx.play(t,y,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=s,events=True,root=ROOT)
print('focuses',r['nf'],'bk',r['bk'],'prot',r['prot'],'bad',r['bad'][:3])
