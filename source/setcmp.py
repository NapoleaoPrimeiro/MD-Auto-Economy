"""setcmp.py OUT YEARS TAGS SEEDS NAME=SETTINGS.json|- .. [events] [p=N] [gen=DIR/] : complete sets of settings (from settle.py) against each other; first = reference; every seed has its own luck"""
import sys,json,math,os,subprocess;sys.path.insert(0,'.')
import world,focusx
from multiprocessing import Pool
def build(name,S,gen=''):
    p=dict(S.get('P',{}));km=S.get('km',{})
    if km:p['km']=km
    q=subprocess.run([sys.executable,gen+'gen10e.py',os.getcwd()+'/build/SC_'+name],env=dict(os.environ,MDP=json.dumps(p)),capture_output=True,text=True);assert q.returncode==0,q.stderr[-500:]
def one(a):
    m,S,t,s,y,ev=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True
    import resw,focpol
    st=world.World.step_week;n=[0];Y=[]
    def step(W,*p,**k):
        r=st(W,*p,**k);n[0]+=1;v=W.main.v
        if n[0]==1:Y.append([round(v['gdp_total'],3)])
        if n[0]%52==0:Y.append([round(v['gdp_total'],2),round(v.get('debt',0)/v['gdp_total'],3),round(v.get('interest_rate',0),1),round(W.main.ex['pp']),W.main.ex.get('ndry',0),len(getattr(W,'prot',{}) or {})])
        return r
    world.World.step_week=step
    try:
        resw.use({},base=S.get('res',{}));focpol.use(S.get('foc',{}))
        r=focusx.play(t,y,'wise',mod=focusx.SP+f'build/SC_{m}/MD_Auto_Economy',seed=s,events=ev);return dict(m=m,t=t,s=s,Y=Y,F=[(q[0],q[1]) for q in r['log'] if q[1][0]!='('],bad=r['bad'])
    except Exception:
        import traceback;return dict(m=m,t=t,s=s,err=traceback.format_exc()[-600:])
def show(R,M,ys=(3,5,8,10,15,20,25)):
    G={(r['m'],r['t'],r['s']):r for r in R if 'err' not in r};E=[r for r in R if 'err' in r]
    if E:print(len(E),'errors',E[0]['m'],E[0]['t'],E[0]['err'][-300:])
    T=sorted({k[1] for k in G});tot={m:{} for m in M[1:]}
    for m in M[1:]:
        o=[]
        for y in ys:
            d={}
            for t in T:
                a=[100*math.log(r['Y'][y][0]/r['Y'][0][0]) for k,r in G.items() if k[0]==m and k[1]==t and len(r['Y'])>y];b=[100*math.log(r['Y'][y][0]/r['Y'][0][0]) for k,r in G.items() if k[0]==M[0] and k[1]==t and len(r['Y'])>y]
                if a and b:d[t]=sum(a)/len(a)-sum(b)/len(b)
            if len(d)<3:continue
            v=sorted(d.values());k=len(v);w=v[k//10:k-k//10] if k>=10 else v;me=sum(v)/k;se=(sum((x-me)**2 for x in v)/(k-1)/k)**.5;o.append(f'y{y} {me:+.1f} ±{se:.1f} (trimmed {sum(w)/len(w):+.1f}, {sum(x>0 for x in v)}/{k} up)');tot[m][y]=d
        print(m.ljust(10),' | '.join(o))
    return tot
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a!='events' and not a.startswith(('p=','gen='))];out,y,T,S,*M=A;n=int(next((a[2:] for a in sys.argv if a.startswith('p=')),4));gen=next((a[4:] for a in sys.argv if a.startswith('gen=')),'');M=dict(a.split('=',1) for a in M);M={k:(json.load(open(v)) if v!='-' else {}) for k,v in M.items()}
    if T.endswith('.txt'):T=open(T).read().strip()
    R=[json.loads(l) for l in open(out)] if os.path.exists(out) else [];done={(r['m'],r['t'],r['s']) for r in R if 'err' not in r}
    for k,v in M.items():build(k,v,gen)
    import warm;warm.warm(mods=(focusx.SP+f'build/SC_{next(iter(M))}/MD_Auto_Economy',))
    with Pool(n,maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,[(m,M[m],t,int(s),float(y),'events' in sys.argv) for s in S.split(',') for t in T.split(',') for m in M if (m,t,int(s)) not in done]):R.append(r);open(out,'a').write(json.dumps(r)+'\n')
    show(R,list(M))
