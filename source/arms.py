"""arms.py YEARS TAGS SEED BUILD .. : military factories, their speed and GDP every 2 years"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import world,focusx;from multiprocessing import Pool
def one(a):
    y,t,s,b=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
    import focpol,marks;focpol.ANYSEED=s;focpol.usepanel(False);M=json.load(open('data/mi.json'));marks.use(M.get('more'),M.get('farm'),M.get('fix'),M.get('port'),M.get('ppa'));world.World.ADV=True
    st=world.World.step_week;n=[0];O=[];out=[0.0]
    def step(W,*p,**k):
        r=st(W,*p,**k);n[0]+=1;v=W.main.v;m=W.main;f=W.lvl(m,'arms_factory');sp=max(1+W.mod(m,'industrial_capacity_factory'),0);out[0]+=f*sp/52
        if n[0]%104==0:O.append((round(v['gdp_total']),round(f),round(sp,2),round(out[0]),v.get('military_law')))
        return r
    world.World.step_week=step
    focusx.play(t,y,'wise',mod=focusx.SP+'build/'+b+'/MD_Auto_Economy',seed=s,events=True)
    return b,t,O
if __name__=='__main__':
    Y=float(sys.argv[1]);T=sys.argv[2].split(',');S=int(sys.argv[3]);J=[(Y,t,S,b) for t in T for b in sys.argv[4:]]
    with Pool(3,maxtasksperchild=1) as p:
        for b,t,O in p.imap(one,J):print(t,b,'(gdp, military factories, speed, factory-years so far, army law)',O,flush=True)
