"""warlead.py OUT YEARS TAGS SEEDS STARTMODES SWITCHYEARS [root=md]: the goal changes to army after k years; every year: GDP, military factories, their speed, factory-years so far, inflation, debt"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import world,focusx;from multiprocessing import Pool
def one(a):
    t,s,m,k,y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
    import focpol,marks;focpol.ANYSEED=s;focpol.usepanel(False);M=json.load(open('data/mi.json'));marks.use(M.get('more'),M.get('farm'),M.get('fix'),M.get('port'),M.get('ppa'));world.World.ADV=True
    st=world.World.step_week;n=[0];O=[];out=[0.0]
    def step(W,*p,**kw):
        if n[0]==round(k*52)+1:W.main.v['MDAE_mode']=2.0
        r=st(W,*p,**kw);n[0]+=1;v=W.main.v;m_=W.main;f=W.lvl(m_,'arms_factory');sp=max(1+W.mod(m_,'industrial_capacity_factory'),0);out[0]+=f*sp/52
        if n[0]%52==0:O.append([round(v['gdp_total'],1),round(f),round(sp,2),round(out[0],1),round(v.get('inflation_rate_var',0),2),round(v.get('debt',0)/v['gdp_total'],2)])
        return r
    world.World.step_week=step
    try:r=focusx.play(t,y,'wise',mod=focusx.SP+'build/'+{1:'RG',0:'RB'}[m]+'/MD_Auto_Economy',seed=s,events=True);return dict(t=t,s=s,m=m,k=k,Y=O,bk=r['bk'])
    except Exception:
        import traceback;return dict(t=t,s=s,m=m,k=k,err=traceback.format_exc()[-500:])
if __name__=='__main__':
    o,y,T,S,M,K=sys.argv[1:7];J=[(t,int(s),int(m),float(k),float(y)) for s in S.split(',') for t in T.split(',') for m in M.split(',') for k in K.split(',')]
    with Pool(4,maxtasksperchild=1) as p,open(o,'a') as f:
        for r in p.imap_unordered(one,J):f.write(json.dumps(r)+'\n');f.flush()
