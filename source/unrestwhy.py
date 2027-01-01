"""unrestwhy.py BUILD TAG SEED YEARS [events] [every=13] [root=md] : where the protest strength comes from, quarter by quarter"""
import sys;sys.path.insert(0,'.')
import world,focusx,warm
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)}
if __name__=='__main__':
    b,t,s,y=[a for a in sys.argv[1:] if '=' not in a and a!='events'][:4];M=focusx.SP+f'build/{b}/MD_Auto_Economy';warm.warm(focusx.SP+O.get('root','md203'),(M,));world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;st=world.World.step_week;n=[0];E=int(O.get('every',13))
    L=(('adm','expected_adm_spending','bureau_law'),('pol','expected_police_spending','police_law'),('edu','expected_edu_spending','education_law'),('hea','expected_health_spending','health_law'),('wel','expected_welfare_spending','social_law'),('mil','expected_military_sp','military_law'))
    print(f'{b} {t}\n year strength | gap/2 interest  cb slump | stab coal  | interest rate, cb rate, debt/GDP, inflation | mission | biggest gaps')
    def step(W,*p,**k):
        r=st(W,*p,**k);n[0]+=1;me=W.main;v=me.v;g=v.get
        if n[0]%E==0:
            G={a:g(e,0)-g(l,0) for a,e,l in L};I=me.ex['ideas'];m=me.ex['missions'];i=g('interest_rate',0);c=g('cb_policy_rate',0)
            ms='REVOLT' if 'MD_incoming_revolt' in m else 'movement' if 'MD_incoming_protest_movement' in m else ''
            print(f'{2000+W.day/365:7.2f} {g("protest_strength",0):5.0f} | {sum(G.values())/2:+5.1f} {max(0,i-8.9)/2:+5.1f} {max(0,c-8.9)/2:+5.1f} {3*("recession" in I)+4*("depression" in I):4d} | {W.stab(me):.2f} {g("government_coalition_strength",0):.2f} | {i:5.1f} {c:5.1f} {g("debt",0)/max(g("gdp_total",1),1e-9):5.2f} {g("inflation_rate_var",0):5.2f} | {ms:8s} {"collapse" if "bankruptcy_incoming_collapse" in m else "":8s}| '+' '.join(f'{a}{x:+.0f}' for a,x in sorted(G.items(),key=lambda z:-z[1]) if x>0)+f' un {g("MDAE_unrest",-1):.1f}')
        return r
    world.World.step_week=step;r=focusx.play(t,float(y),'wise',mod=M,seed=int(s),events='events' in sys.argv,root=O.get('root','md203'))
