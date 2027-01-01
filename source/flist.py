"""Best order of national focuses for every focus tree.
   flist.py pick OUT N DESIGN..                      : the N best games of every country in the random designs, after taking the effect of the mod's settings out (rdgp.py); lists as {t,k,tree,L}
   flist.py search OUT BUILD YEARS TAGS|FILE N [w=JSONFILE] [span=2] [p=4] [first=0] : N ways of choosing focuses for every country (weights drawn at random around the base of the country), quiet games
   flist.py grow OUT LISTS BUILD YEARS N SEED [top=2] [span=2] [p=4] : N variants of the best lists of every country: a new end after the first focuses, or a new start before the rest; all with the same luck
   flist.py replay OUT LISTS BUILD YEARS SEEDS [top=N] [cross] [ref] [none] [events] [p=4]  : the lists again as fixed orders; cross = every list of a tree in all sample countries of that tree; ref = also the live player
   flist.py best LISTS OUT.. [json=FILE]             : average over years 5,10,15,20 and seeds, winner of every tree"""
import sys,json,os,random,math,collections;sys.path.insert(0,'.')
import world,focusx,focpol
focusx.WSEED=True
from multiprocessing import Pool
SP=focusx.SP
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a and not a.startswith('-'))}
YS=(5,10,15,20)
def game(b,t,s,y,ev=False):
    st=world.World.step_week;n=[0];Y=[]
    def step(W,*p,**k):
        r=st(W,*p,**k);n[0]+=1
        if n[0]==1:Y.append(round(W.main.v['gdp_total'],3))
        if n[0]%52==0:Y.append(round(W.main.v['gdp_total'],2))
        return r
    world.World.step_week=step
    return focusx.play(t,y,'wise',mod=SP+f'build/{b}/MD_Auto_Economy',seed=s,events=ev,root=O.get('root','md203')),Y
def one(a):
    kind,b,t,i,y,x=a;import focussim
    if 'tree' in O:focussim.FORCE={t:O['tree']}
    sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={}
    try:
        if kind=='s':
            r=random.Random(f'{t}{i}');X={} if i==0 else {k:round(r.uniform(-1,1),3) for k in focpol.FF};focpol.use(X,span=float(O.get('span',2)),base=x);q,Y=game(b,t,r.randint(1,10**6),y);return dict(t=t,i=i,tree=q['tree'],Y=Y,x=X,F=[(d,z) for d,z in q['log'] if z[0]!='('],bad=q['bad'])
        if kind=='g':
            L,head,k,X,sd=x
            if X is None:focpol.uselist(L)
            else:focpol.usemix(L,k,X,span=float(O.get('span',2)),base={},head=head)
            q,Y=game(b,t,sd,y);return dict(t=t,i=i,tree=q['tree'],Y=Y,x=X,k=k,head=head,F=[(d,z) for d,z in q['log'] if z[0]!='('],bad=q['bad'])
        ev='events' in sys.argv
        if x is None:focpol.use(json.load(open(O['foc'])).get('foc',{}) if 'foc' in O else 'new')
        else:focpol.uselist({x[0]:x[1]},hold=float(x[2].split('#h')[1]) if '#h' in x[2] else None)
        q,Y=game(b,t,i,y,ev);return dict(t=t,k=x[2] if x else 'live',s=i,tree=q['tree'],Y=Y,n=q['nf'],bad=q['bad'])
    except Exception:
        import traceback;return dict(t=t,i=i,s=i,k=x[2] if kind=='r' and x else 'live',err=traceback.format_exc()[-500:])
def score(Y):
    ys=[y for y in YS if y<len(Y)] or [len(Y)-1];return 100*sum(math.log(Y[y]/Y[0]) for y in ys)/len(ys)
def run(J,out,b):
    import warm;warm.warm(SP+O.get('root','md203'),mods=(SP+f'build/{b}/MD_Auto_Economy',))
    with Pool(int(O.get('p',4)),maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,J):open(out,'a').write(json.dumps(r)+'\n')
def rows(f):return [r for r in map(json.loads,open(f)) if 'err' not in r] if os.path.exists(f) else []
def tags(T):return (open(T).read().strip() if T.endswith('.txt') else T).replace('\n','').split(',')
def pick(fs,N):
    """residual of every game = result minus what the settings of the mod explain"""
    import rdgp,numpy as np
    TR=dict((t,f) for t,f,_,_ in json.load(open('data/treetag.json')));R=[r for r in rdgp.load(fs) if len(r['Y'])>=15];ys=lambda r:[y for y in YS if y<=len(r['Y'])]
    g=rdgp.GP(R,None,yf=lambda r:100*sum(math.log(r['Y'][y-1][0]/r['g0']) for y in ys(r))/len(ys(r)))
    S=g.slopes();mod=[j for j,k in enumerate(g.N) if k[:2]!='f_'];E=np.array([sum(S[g.N[j]][0]*g.X[i,j]*g.m[g.c[i]] for j in mod) for i in range(g.n)]);z=g.y-E;D=collections.defaultdict(list)
    for i,r in enumerate(R):
        if r.get('F') and r['i']>=110000:D[r['t']].append((z[i],r))
    import focusdata,focsafe,focussim
    _,FX_=focusdata.load(SP+'md203');E=focussim.evindex(SP+'md203');ok=lambda i:i in FX_ and not focsafe.why(FX_[i],E,i)
    o=[]
    for t,L in D.items():
        L.sort(key=lambda q:-q[0]);m=sum(q[0] for q in L)/len(L)
        for v,r in L[:N]:o.append(dict(t=t,k=r['i'],tree=TR[t],v=round(v-m,1),n=len(L),L=[q for _,q in r['F'] if ok(q)]))
    return o
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if '=' not in a and a not in('cross','ref','events','none')]
    if A[0]=='pick':
        o=pick(A[3:],int(A[2]));open(A[1],'w').write('\n'.join(map(json.dumps,o))+'\n');print(len(o),'lists,',len({x['t'] for x in o}),'countries; gain over the average game of the country:',round(sum(x['v'] for x in o)/len(o),1),'%')
    elif A[0]=='search':
        _,out,b,y,T,N=A;W=json.load(open(O['w'])) if 'w' in O else {};f=int(O.get('first',0));done={(r['t'],r['i']) for r in rows(out)}
        run([('s',b,t,i,float(y),W.get(t,W.get('*',{}))) for i in range(f,f+int(N)) for t in tags(T) if (t,i) not in done],out,b)
    elif A[0]=='grow':
        _,out,inp,b,y,N,S=A;C=collections.defaultdict(list);J=[];done={(r['t'],r['i']) for r in rows(out)};S=int(S);n=int(O.get('top',2))
        for x in rows(inp):
            if len(C[x['t']])<n:C[x['t']].append(x)
        for i in range(int(N)):
            for t,Q in C.items():
                r=random.Random(f'{t}{S}{i}');q=Q[i%len(Q)];l={q['tree']:q['L']}
                # the first variants are the lists themselves
                z=(l,False,0,None,S) if i<len(Q) else (l,r.random()<.5,r.choice((3,6,10,15,22,30)),{k:round(r.uniform(-1,1),3) for k in focpol.FF},S)
                if (t,S*1000+i) not in done:J.append(('g',b,t,S*1000+i,float(y),z))
        print(len(J),'games',flush=True);run(J,out,b)
    elif A[0]=='replay':
        _,out,inp,b,y,S=A;L=rows(inp);n=int(O.get('top',99));C=collections.defaultdict(list);TT=collections.defaultdict(list)
        for x in L:
            if len(C[x['t']])<n:C[x['t']].append(x)
            if x['t'] not in TT[x['tree']]:TT[x['tree']].append(x['t'])
        done={(r['t'],r['k'],r['s']) for r in rows(out)};J=[]
        for s in map(int,S.split(',')):
            for t,Q in C.items():
                for x in Q:
                    for u in (TT[x['tree']] if 'cross' in sys.argv else [t]):
                        if (u,x['k'],s) not in done:J.append(('r',b,u,s,float(y),(x['tree'],x['L'],x['k'])))
                if 'none' in sys.argv and (t,'none',s) not in done:J.append(('r',b,t,s,float(y),(Q[0]['tree'],[],'none')))
                if 'ref' in sys.argv and (t,'live',s) not in done:J.append(('r',b,t,s,float(y),None))
        print(len(J),'games',flush=True);run(J,out,b)
    elif A[0]=='best':
        L={(x['tree'],x['k']):x for x in rows(A[1])};L.update({(f,'none'):dict(L=[]) for f,_ in list(L)});R=[r for f in A[2:] for r in rows(f)];G=collections.defaultdict(dict)
        for r in R:G[(r['t'],r['s'])][r['k']]=score(r['Y'])
        T=collections.defaultdict(lambda:collections.defaultdict(list));tr={r['t']:r['tree'] for r in R}
        for (t,s),d in G.items():
            m=sum(d.values())/len(d)
            for k,v in d.items():T[tr[t]][k].append(v-m)
        o={};live=[]
        for f,d in sorted(T.items()):
            n=max(map(len,d.values()));q=sorted(((sum(v)/len(v),k,len(v)) for k,v in d.items() if len(v)>=.7*n),key=lambda z:-z[0]);b=[z for z in q if z[1]!='live'][0];o[f]=L[(f,b[1])]['L']
            l=[z for z in q if z[1]=='live'];live+= [b[0]-l[0][0]] if l else []
            print(f'{f:40s} best {b[1]} {b[0]:+.1f}% over {len(q)} ways, second {q[1][0]:+.1f}' if len(q)>1 else f,'live %+.1f'%l[0][0] if l else '','games',b[2],'focuses',len(o[f]))
        if live:print('best list against the live player: %+.1f %%'%(sum(live)/len(live)))
        if 'json' in O:json.dump(o,open(O['json'],'w'));print(len(o),'trees written')
