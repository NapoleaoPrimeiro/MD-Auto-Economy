"""budt.py BUILD TAG SEED YEARS [every=13] [set=data/mh.json] [foc=panel] : one game, the budget item by item in % of GDP a year, with laws, taxes, inflation, Political Power"""
import sys,json;sys.path.insert(0,'.')
import world,focusx,focussim;sys.modules['__main__'].Data=world.Data
import focpol,marks
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);B,T,S,Y=A[0],A[1],int(A[2]),float(A[3]);E=int(O.get('every',13))
world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;focpol.ANYSEED=S;M=json.load(open(O.get('set','data/mh.json')))
fo=O.get('foc','panel')
if fo.startswith('list='):focpol.uselist(json.load(open(fo[5:])))
else:focpol.usepanel({'panel':False,'panelown':True,'panelany':'any'}[fo])
marks.use(M.get('more'),M.get('farm'),M.get('fix'),M.get('port'),M.get('ppa'));world.World.ADV=True
K=dict(bur='bureaucracy_gain',mil='defence_gain',pol='security_gain',edu='education_gain',hea='health_gain',soc='welfare_gain',inf='infra_gain',oth='additional_expenses_rate',bor='border_control_gain',un='united_nations_expenses',int='debt_rate')
I=dict(tax='tax_gain',res='resource_sale_rate',inv='int_investments_collected_rate',add='additional_income_rate')
L=('bureau_law','police_law','education_law','health_law','social_law','military_law')
st=world.World.step_week;n=[0];pp=[0]
print('year gdp | bal | '+' '.join(f'{k:>4}' for k in K)+' | '+' '.join(f'{k:>4}' for k in I)+' | infl adj  cb  cyc | debt int% | pt ct | bur pol edu hea soc mil | PP pp/d | stab | floor brake')
CY=('depression','recession','stagnation','stable_growth','fast_growth','economic_boom')
def step(W,*a,**k):
    r=st(W,*a,**k);n[0]+=1;v=W.main.v
    if n[0]==1 or n[0]%E==0:
        g=v['gdp_total'];f=lambda q:5200*(v.get(q,0) or 0)/g
        z=next((i for i,q in enumerate(CY) if q in W.main.ex['ideas']),-1);t=W.main.arr.get('year_quarter_inflation_tracker') or [0]*4
        print(f"{n[0]/52:4.2f} {g:5.0f} |{f('treasury_rate'):5.0f}| "+' '.join(f"{f(q):4.1f}" for q in K.values())+' | '+' '.join(f"{f(q):4.1f}" for q in I.values())+f" | {v.get('inflation_rate_var',0)*100:4.0f} {t[-1]*100 if t else 0:4.0f} {v.get('cb_policy_rate',0):3.0f} {z} | {100*v.get('debt',0)/g:4.0f} {v.get('interest_rate',0):4.1f} | {v.get('population_tax_rate',0):2.0f} {v.get('corporate_tax_rate',0):2.0f} | "+' '.join(f"{v.get(q,0):3.0f}" for q in L)+f" | {W.main.ex['pp']:4.0f} {W.ppday(W.main):4.1f} | {W.stab(W.main):4.2f} | {v.get('MDAE_service',0):4.2f}")
    return r
world.World.step_week=step
r=focusx.play(T,Y,'wise',mod=focusx.SP+f'build/{B}/MD_Auto_Economy',seed=S,events=True);print(r.get('bk'))
