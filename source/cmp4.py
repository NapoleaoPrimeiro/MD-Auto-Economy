"""cmp4.py OUT YEARS TAGS|FILE SEEDS NAME=BUILD:FOCUS:RESEARCH[:SETTINGS.json] .. [events] [p=N] [root=md] : builds and ways of playing against each other, first = reference, every seed has its own luck.
FOCUS: panel (does what the panel says) | panelown (the same, and chooses himself like 'wise' when the panel names none) | panelany (the same, and takes any focus that can start when the panel names none) | live (focpol, weights of SETTINGS) | wise (old player of version 1.1) | none | list=FILE    RESEARCH: adv (does what the panel says) | old (measured order) | new (formula, worths of SETTINGS) | date"""
import sys,json,math,os;sys.path.insert(0,'.')
import world,focusx
from multiprocessing import Pool
ROOT=next((a[5:] for a in sys.argv if a.startswith('root=')),'md203')   # md = Millennium Dawn 2.1
OPT=json.loads(next((a[4:] for a in sys.argv if a.startswith('opt=')),'{}'))
CY=('depression','recession','stagnation','stable_growth','fast_growth','economic_boom')
def one(a):
    name,spec,t,s,y,ev=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']=OPT;focusx.WSEED=True
    b,fo,re_,*st_=spec.split(':');S=json.load(open(st_[0])) if st_ else {}
    st=world.World.step_week;n=[0];Y=[]
    def step(W,*p,**k):
        if S.get('home') and n[0]==S.get('homew',4) and W.main.ex.get('army'):   # the player sends part of the divisions home: their weapons go to the depot
            A=W.main.ex['army'];k_=1-S['home']
            for q_ in('bat','army','mp','div'):
                X=A[q_]
                for e in(list(X) if isinstance(X,dict) else range(len(X))):
                    if q_=='army':A['stock'][e]+=X[e]*(1-k_)
                    X[e]*=k_
        if S.get('homeh') and not n[1:] and W.main.ex.get('army') and n[0]%4==0 and W.main.v.get('MDAE_army_pct',0)>S['homeh'] and (W.main.v.get('MDAE_tight',0)>.25 or 'bankruptcy_incoming_collapse' in W.main.ex.get('missions',{})):   # the player sends half of the divisions home when the panel asks for it, once
            n.append(1);A=W.main.ex['army']
            for q_ in('bat','army','mp','div'):
                X=A[q_]
                for e in(list(X) if isinstance(X,dict) else range(len(X))):
                    if q_=='army':A['stock'][e]+=X[e]*.5
                    X[e]*=.5
        if S.get('pp'):W.main.ex['pp']+=S['pp']   # what if: more Political Power a week
        if S.get('cash'):W.main.v['treasury']=W.main.v.get('treasury',0)+W.main.v['gdp_total']*S['cash']/5200   # what if: a gift of money every week, in % of GDP a year
        if S.get('stab'):W.main.v['x_stab']=S['stab']
        if S.get('pp0') and n[0]==1:W.main.ex['pp']+=S['pp0']   # what if: a gift of Political Power at the start
        r=st(W,*p,**k);n[0]+=1;v=W.main.v
        if S.get('proj'):
            import projects;projects.apply(W,S['proj'])   # special projects the player does
        if S.get('risk') and v.get('MDAE_mode')==1 and v.get('debt_rate',0)*100>S['risk']*max(v.get('potential_income',0),.001):v['MDAE_mode']=0.0   # the player follows the warning and chooses 'balanced'
        if n[0]==1:Y.append([round(v['gdp_total'],3)])
        if n[0]%52==0:Y.append([round(v['gdp_total'],2),round(v.get('debt',0)/v['gdp_total'],3),round(v.get('interest_rate',0),1),round(W.main.ex['pp']),W.main.ex.get('ndry',0),round(W.stab(W.main),2),round(v.get('total_unemployed_percentage_display',0),3),next((k for k,i in enumerate(CY) if i in W.main.ex['ideas']),-1),round(5200*v.get('treasury_rate',0)/v['gdp_total'],1),round(v.get('inflation_rate_var',0),2),round(v.get('cb_policy_rate',0),1)])
        return r
    world.World.step_week=step
    try:
        import resw,focpol
        focpol.ANYSEED=s
        if fo in('panel','panelown','panelany'):focpol.usepanel({'panel':False,'panelown':True,'panelany':'any'}[fo])
        elif fo=='live':focpol.use(S.get('foc',{}))
        elif fo.startswith('list='):focpol.uselist(json.load(open(fo[5:])))
        if S.get('ans')=='marks':
            import marks;marks.use(S.get('more'),S.get('farm'),S.get('fix'),S.get('port'),S.get('ppa'),S.get('ppx',0))   # the answers the mod marks in the event windows
        elif S.get('ans'):
            import focussim;focussim.Focus.ANS=S['ans']   # answers to events, by number of the option
        if re_=='adv':world.World.ADV=True
        elif re_=='new':resw.use({},base=S.get('res',{}))
        elif re_=='date':world.World.order=lambda W:(lambda k:-W.D.techs[k]['year'])
        r=focusx.play(t,y,'none' if fo=='none' else 'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=s,events=ev,root=ROOT)
        return dict(m=name,t=t,s=s,Y=Y,nf=r['nf'],bad=r['bad'],unk=r['unk'][:5],unkT=r['unkT'][:5],bk=r['bk'],pr={k:v for k,v in r['prot'].items() if k in('movements','ended','revolts','revolt days','civil wars','rebel states','fires paid','fires lost')},zero=r['zero'],F=[(q[0],q[1]) for q in r['log'] if q[1][0]!='('] if 'keep' in sys.argv else None)
    except Exception:
        import traceback;return dict(m=name,t=t,s=s,err=traceback.format_exc()[-600:])
if __name__=='__main__':
    from setcmp import show
    A=[a for a in sys.argv[1:] if a not in('events','keep') and not a.startswith(('p=','opt=','root='))];out,y,T,S,*M=A;n=int(next((a[2:] for a in sys.argv if a.startswith('p=')),4));M=dict(a.split('=',1) for a in M)
    if T.endswith('.txt'):T=open(T).read().strip()
    R=[json.loads(l) for l in open(out)] if os.path.exists(out) else [];done={(r['m'],r['t'],r['s']) for r in R if 'err' not in r}
    import warm;warm.warm(focusx.SP+ROOT,mods=tuple(focusx.SP+f'build/{b}/MD_Auto_Economy' for b in {v.split(':')[0] for v in M.values()}))
    with Pool(n,maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,[(m,M[m],t,int(s),float(y),'events' in sys.argv) for s in S.split(',') for t in T.split(',') for m in M if (m,t,int(s)) not in done]):R.append(r);open(out,'a').write(json.dumps(r)+'\n')
    show(R,list(M));bad=[(r['m'],r['t'],r['bad']) for r in R if r.get('bad')];print('remarks',bad[:6],len(bad))
