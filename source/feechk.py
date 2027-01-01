"""feechk.py BUILD TAG,TAG YEARS: how often the mod borrows and pays back, and what the 1% fee costs"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import world,focusx;from multiprocessing import Pool
def one(a):
    b,t,Y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
    import focpol,marks;focpol.ANYSEED=952;focpol.usepanel(False);M=json.load(open('data/mi.json'));marks.use(M.get('more'),M.get('farm'),M.get('fix'),M.get('port'),M.get('ppa'));world.World.ADV=True
    run=world.World.run;C=dict(b=0,r=0,fee=0.0,back=0.0,flip=0,last='',g=0.0,n=0,dry=0)
    def r(W,name,s,*p,**k):
        d0,t0=W.main.v.get('debt',0),W.main.v.get('treasury',0);x=run(W,name,s,*p,**k)
        if name=='MDAE_weekly':
            d=W.main.v['debt']-d0
            if d>1e-9:C['b']+=1;C['fee']+=d*0.01;C['flip']+=C['last']=='r';C['last']='b'
            elif d<-1e-9:C['r']+=1;C['back']+=-d;C['flip']+=C['last']=='b';C['last']='r'
        return x
    st=world.World.step_week
    def step(W,*p,**k):
        x=st(W,*p,**k);C['g']+=W.main.v['gdp_total']/52;C['n']+=1;C['dry']+=W.main.v.get('fuel_ratio',1)<=0.001 if 'fuel_ratio' in W.main.v else 0;return x
    world.World.run=r;world.World.step_week=step
    focusx.play(t,Y,'wise',mod=focusx.SP+'build/'+b+'/MD_Auto_Economy',seed=952,events=True)
    return t,C
if __name__=='__main__':
    with Pool(2,maxtasksperchild=1) as p:
        for t,C in p.imap(one,[(sys.argv[1],t,float(sys.argv[3])) for t in sys.argv[2].split(',')]):print(t,{k:round(v,2) if isinstance(v,float) else v for k,v in C.items()},'fee in % of GDP a year',round(C['fee']/C['g']*100,3),flush=True)
