"""natworth.py BUILD OUT YEARS.. : plays each country and asks at those years what every allowed special decision would be worth, whether its conditions hold or not"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import os;os.environ.setdefault('MDP','{"natmin":0.01}')
import sys,json,re,collections,time;sys.path.insert(0,HERE)
import world,focusx,focpol,gen10m,natcomp,natlist,aidec
from dsl import build
from pdx import parse,Fr
from multiprocessing import Pool
def effs():
    """one effect for each decision: NT_name leaves mdt_val, mdt_lump, mdt_cost"""
    E={}
    for i,n,V in gen10m.entries():
        for ver,d,CAT in V:
            if ver=='new':continue
            c=natcomp.Comp('md203',d);L=c.lines('    ');p=gen10m.price(d)
            if not c.n or c.unknown or p is None or isinstance(p,str):continue
            s=f'NT_{n}:\n    MDAE_zero!\n    t.nat_pp := 0\n    t.cost := {p:g}\n'+'\n'.join(L)+'''
    if t.nat_pp < 0:
        t.cost -= t.nat_pp
    elif t.nat_pp > 0:
        t.gv += t.nat_pp*v.pp_worth*0.001
    t.x := t.soft
    MDAE_money_worth!
    t.vg := t.gv
    t.vs := t.ds*100*t.sig
    t.vm := t.lump/t.gdp*-15*t.lam
    t.val := t.vg + t.vs + t.vm
'''
            for k,_,b in parse(build(s)):E[k]=b
    return E
def ask(W,names,E):
    me=W.main;o={};W.tmp.clear();W.root_scope=me;q=W.reason;W.reason='mod'
    for n,b in E.items():
        if n not in W.E and n[3:] in names:W.E[n]=(b,{})
    pre='''NTPRE:
    MDAE_read!
    MDAE_faction_worth!
    t.nat_pt := t.cw*t.one/t.speed*0.685
    t.nat_cor := t.f_tax*0.03 + 0.04
'''
    W.E['NTPRE']=(parse(build(pre))[0][2],{});W.run('NTPRE',me)
    for n in names:
        if 'NT_'+n in W.E:
            W.run('NT_'+n,me);t=W.tmp;o[n]=[round(float(t.get('mdt_'+k,0) or 0),3) for k in('val','vg','vs','vm','cost','lump')]
    o['_']={k:round(float(W.tmp.get('mdt_'+k,0) or 0),4) for k in('gdp','f_spd','pg','ppd','sig','lam','cw','one','soft','f_tax','nat_pt')};W.tmp.clear();W.reason=q;return o
def go(a):
    t,names,b,Y=a
    try:
        sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);focusx.WSEED=True;focpol.usepanel(True);world.World.ADV=True
        R={};st=world.World.step_week;w=[0]
        def s(W,*p,**k):
            r=st(W,*p,**k);w[0]+=1
            for y in Y:
                if w[0]==int(y*52):R[y]=ask(W,names,ES)
            return r
        world.World.step_week=s
        try:focusx.play(t,max(Y)+.1,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=1,events=True,root='md203')
        finally:world.World.step_week=st
        return dict(t=t,r=R)
    except Exception:
        import traceback;return dict(t=t,err=traceback.format_exc()[-500:])
if __name__=='__main__':
    b,out=sys.argv[1:3];Y=[float(x) for x in sys.argv[3].split(',')];A=json.load(open('natallow203.json'));T=sys.argv[4].split(',') if len(sys.argv)>4 else list(A);ES=effs();print(len(ES),'effects');t0=time.time()
    import os
    if os.environ.get('NATNAMES'):A={t:os.environ['NATNAMES'].split(',') for t in A}
    J=[(t,A[t],b,Y) for t in T if A.get(t) and (len(A[t])>37 or len(sys.argv)>4)];J.sort(key=lambda j:-len(j[1]))
    with Pool(4,maxtasksperchild=4) as p,open(out,'w') as f:
        for r in p.imap_unordered(go,J,1):f.write(json.dumps(r)+'\n');f.flush()
    print('done',round(time.time()-t0))
