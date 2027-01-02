"""natwatch.py BUILD YEARS OUT [root] : plays every country that has clean economic decisions and notes when each one could be pressed"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,collections,time;sys.path.insert(0,HERE)
import world,run10,focusx,focpol,aidec,natlist
from pdx import Fr
from multiprocessing import Pool
def allowed(W,me,D,CAT,names):
    fr=Fr(me);o=[];cc={}
    for n in names:
        d=D[n]['d'];C=d['_C'];c=CAT.get(d['_cat'],{})
        def ok(b,C):
            W.tmp.clear();return bool(W.trig(b,{**W.consts,**C})(fr)) if isinstance(b,list) else True
        if d['_cat'] not in cc:cc[d['_cat']]=ok(c.get('allowed'),{})
        if cc[d['_cat']] and ok(d.get('allowed'),C):o.append(n)
    return o
def first(a):
    t,root=a;sys.modules['__main__'].Data=world.Data
    global N,CAT
    N,_=natlist.clean(root,True);_,CAT=aidec.load(natlist.natdec.SP+root);W=run10.World(run10.SP+root,t,seed=1);return t,allowed(W,W.main,N,CAT,N)
class Watch:
    def __init__(X,W,names,N,CAT):
        X.W=W;X.L=[];me=W.main
        for n in names:
            d=N[n]['d'];C=d['_C'];c=CAT.get(d['_cat'],{})
            t=lambda b:W.trig(b,{**W.consts,**C}) if isinstance(b,list) else None
            X.L.append((n,[q for q in(t(c.get('visible')),t(c.get('available')),t(d.get('visible')),t(d.get('available')),t(d.get('custom_cost_trigger'))) if q]))
        X.seen=collections.defaultdict(list);X.bad=collections.Counter()
    def month(X,y):
        W=X.W;fr=Fr(W.main)
        for n,T in X.L:
            W.tmp.clear()
            try:
                if all(q(fr) for q in T):X.seen[n].append(round(y,2))
            except Exception as e:X.bad[n+' '+str(e)[:50]]+=1
def go(a):
    t,names,b,y,root=a
    try:
        sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);focusx.WSEED=True;focpol.usepanel(True);world.World.ADV=True
        N,_=natlist.clean(root,True);_,CAT=aidec.load(natlist.natdec.SP+root);box={};st=world.World.step_week;n=[0]
        def s(W,*p,**k):
            if 'X' not in box:box['X']=Watch(W,names,N,CAT)
            r=st(W,*p,**k);n[0]+=1
            if n[0]%4==0:u=dict(W.unk),dict(W.unkT);box['X'].month(W.G.v['year']+W.G.v['month']/12)
            return r
        world.World.step_week=s
        try:r=focusx.play(t,y,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=1,events=True,root=root)
        finally:world.World.step_week=st
        X=box['X'];return dict(t=t,n=len(names),seen={k:[v[0],len(v)] for k,v in X.seen.items()},bad=dict(X.bad),gdp=r['gdp'][-1])
    except Exception:
        import traceback;return dict(t=t,err=traceback.format_exc()[-600:])
if __name__=='__main__':
    b,y,out=sys.argv[1],float(sys.argv[2]),sys.argv[3];root=sys.argv[4] if len(sys.argv)>4 else 'md203';T=open('all231.txt').read().replace('\n','').replace(' ','').split(',');t0=time.time()
    with Pool(4,maxtasksperchild=12) as p:A=p.map(first,[(t,root) for t in T],3)
    gen=[n for n in A[0][1] if sum(n in x for _,x in A)>150];print('allowed for nearly everybody',gen);J=[(t,x,b,y,root) for t,x in A if set(x)-set(gen)];print(len(J),'countries with decisions of their own',round(time.time()-t0));J.sort(key=lambda j:-len(j[1]))
    with Pool(4,maxtasksperchild=2) as p,open(out,'w') as f:
        for r in p.imap_unordered(go,J,1):f.write(json.dumps(r)+'\n');f.flush()
    print('done',round(time.time()-t0))
