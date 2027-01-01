"""fill.py OUT BASE.json BUILD [root=md203] [years=3] [thr=0.0] [p=2] [trees=a,b] [tags=data/treetag.json] [from=OUT_V.json] : the rest of every focus tree behind the tested list of BASE.json.
Every suitable focus (focsafe.py) gets its worth from a trial in the simulator after some years of play, also in branches that only other governments open; then the best path per day comes first.
The panel names the first focus of the list that can be started, so these only show up when the tested ones are done or closed"""
import sys,json,os,collections,re;sys.path.insert(0,'.')
import world,focusx,focpol,focsafe,flist
from focusx import FX
from multiprocessing import Pool
O=flist.O;ROOT=O.get('root','md203');Y=float(O.get('years',3));THR=float(O.get('thr',0.02));OWN=float(O.get('own',0.02))
class Stop(Exception):pass
BUD=re.compile(r'^(decrease|increase|block)_\w*(budget|spending|increase|decrease|health|social|educ|police|bureau|centraliz)|^(social|health|edu|police|bureau)_0\d$')
def laws(b):
    """does the reward change a budget law?"""
    return isinstance(b,list) and any(BUD.search(str(k or '')) or (isinstance(z,str) and BUD.search(z)) or laws(z) for k,_,z in b)
def worths(t,tag,L,b):
    """focus -> worth after Y years in this country"""
    import focussim
    if 'tree' in O:focussim.FORCE={tag:O['tree']}
    sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focpol.use('new');R={}
    def ch(F,gd=False):
        if F.W.day<Y*365:
            for i in L:
                if i in F.X and F.free(i) and F.pre(i) and F.avail(i):return i
            return None
        if not getattr(F,'ext',False):focpol.extend(F)
        S=[i for i in F.X if i not in F.done and not F.polit(i)]
        focpol.comp(F,S);pc=focpol.prices(F)
        for i in S:
            d=F.dryc[i][1] if i in F.dryc else None;run=focpol.WT['run']*F.X[i]['cost']*7*.00183*pc['ppd']
            # a cut of the budget laws looks like a present here, but the mod sets these laws itself and the protests come later
            if d is not None and (d['bal']/pc['g']*100>1.5 or laws(F.X[i]['rw'])):d=None
            R[i]=None if d is None else sum(z*focpol.WT[a] for a,z in focpol.value(d,pc).items())-run
        F.me.ex['fill']=(F.tree['id'],{i:(F.X[i]['cost'],[[q for q in g if q] for g in F.X[i]['pre']]) for i in F.X},sorted(F.done))
        raise Stop(json.dumps(F.me.ex['fill']))
    FX.choose2=ch
    try:focusx.play(tag,Y+1,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=5,events=False,root=ROOT)
    except Stop as e:t2,X,done=json.loads(str(e));return dict(t=t,tag=tag,tree=t2,V=R,X=X,done=done)
    return dict(t=t,tag=tag,err='never asked')
def one(a):
    try:return worths(*a)
    except Exception:
        import traceback;return dict(t=a[0],tag=a[1],err=traceback.format_exc()[-600:])
def order(V,X,L,ok,party,op=lambda i:False):
    """best path per day first; exclusive focuses both stay, the game closes one of them. Party politics count as done: the player decides about them, and the panel then names what they open"""
    X={i:(c,[g for g in G if not any(q in X and party(q) for q in g) and any(q in X for q in g)]) for i,(c,G) in X.items()}
    done=set(L);o=[];n=0
    def path(i,st,memo):
        if i in memo:return memo[i]
        if i in st or len(st)>7 or i not in X or not (ok(i) or op(i)):return None
        s=[i]
        for g in X[i][1]:
            if not g or any(q in done for q in g):continue
            c=[p for p in (path(q,st|{i},memo) for q in g) if p]
            if not c:
                if not st:memo[i]=None
                return None
            b=max(c,key=lambda p:sum(V.get(k) or 0 for k in p)-.02*sum(X[k][0] for k in p));s=b+[k for k in s if k not in b]
        if not st:memo[i]=s
        return s
    while n<400:
        n+=1;best=(THR,None);memo={}
        for i in X:
            if i in done or not ok(i) or V.get(i) is None or V[i]<OWN*X[i][0]:continue   # a focus that only opens others is never the aim itself
            p=path(i,frozenset(),memo)
            if not p or len(p)>6:continue
            s=sum(V.get(k) or 0 for k in p)/max(sum(X[k][0] for k in p),1)*5
            if s>best[0]:best=(s,p)
        if best[1] is None:break
        r=[k for k in best[1] if all(not g or any(q in done for q in g) for g in X[k][1])]
        if not r:break
        k=max(r,key=lambda k:(V.get(k) or 0)/max(X[k][0],1));o.append((k,round(best[0],3)));done.add(k)
    return o
if __name__=='__main__':
    out,base,b=[a for a in sys.argv[1:] if '=' not in a];B=json.load(open(base));T=collections.defaultdict(list)
    for x in json.load(open(O.get('tags','data/treetag.json'))):T[x[1]].append((x[2] if len(x)>2 and isinstance(x[2],(int,float)) else 0,x[0]))
    use=O['trees'].split(',') if 'trees' in O else sorted(B)
    SAMPLE={'generic_focus':['PHI','MOR','KEN','COL','PAK','HUN'],'gulf_focus':['UAE','QAT'],'centralasia':['UZB','KAZ']}
    J=[(t,c,B.get(t,[]),b) for t in use for c in SAMPLE.get(t,[sorted(T[t],reverse=True)[0][1]] if T.get(t) else ['AST'])]
    import warm;warm.warm(focusx.SP+ROOT,mods=(focusx.SP+f'build/{b}/MD_Auto_Economy',))
    import focusdata,focussim;_,FXD=focusdata.load(focusx.SP+ROOT);E=focussim.evindex(focusx.SP+ROOT);C={}
    def ok(i):
        if i not in C:C[i]=i in FXD and not focsafe.why(FXD[i],E,i) and focsafe.plain(i)
        return C[i]
    # a focus that does nothing for the economy itself may stand in the list when it opens one that does; party politics and questions of belief may not: these count as done, the player decides about them
    def op(i):return i in FXD and not focsafe.why(FXD[i],E,i) and not focsafe.econ(i) and focsafe.opener(i)
    def party(i):return i in FXD and not focsafe.why(FXD[i],E,i) and not focsafe.plain(i) and not op(i)
    G=collections.defaultdict(list)
    if 'from' in O:G.update({t:L for t,L in json.load(open(O['from'])).items() if t in use})   # worths kept by an earlier run
    else:
        with Pool(int(O.get('p',2)),maxtasksperchild=1) as p:
            for r in p.imap_unordered(one,J):
                if 'err' in r:print(r['t'],r['tag'],r['err'][-300:]);continue
                G[r['t']].append(r)
    if 'from' not in O:json.dump({t:[dict(tag=r['tag'],V=r['V'],X=r['X'],done=r['done']) for r in L] for t,L in G.items()},open(out.replace('.json','_V.json'),'w'))   # the worths, to try other orders without playing again
    R=json.load(open(out)) if os.path.exists(out) else {}
    for t,L in sorted(G.items()):
        V=collections.defaultdict(list)
        for r in L:
            for i,z in r['V'].items():
                if z is not None:V[i].append(z)
        V={i:sum(z)/len(z) for i,z in V.items()};X={i:(c,g) for i,(c,g) in L[0]['X'].items()};l=B.get(t,[]);o=order(V,X,[i for i in l],ok,party,op);R[t]=[i for i,_ in o];print(f'{t:34s} tested {len(l):3d}  behind them {len(o):3d}  suitable and not listed {len(V)-len(o):3d}',[(i,s) for i,s in o[:4]],flush=True)
    json.dump(R,open(out,'w'));print(sum(map(len,R.values())),'focuses')
