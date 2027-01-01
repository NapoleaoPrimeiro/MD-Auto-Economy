"""race.py OUT BUILD YEARS[,YEARS..] SEEDS KEEP LISTS.. [top=4] [p=4] [trees=single|generic] [root=md] : which list of focuses is best, in rounds.
Every round has a new luck (seed), the same for all lists of a country; after round n only the KEEP[n] best lists of a tree go on. 'none' = no focus at all, 'live' = the chooser itself.
trees=single: trees that one country uses; trees=generic: trees of many countries, every list is played in all sample countries of the tree
   first=N: the first round only in the first N countries of a tree, the second round in the others, later rounds in all of them
   key=N: two lists of a tree count as the same when the first N focuses are equal (30)
   race.py show OUT [LISTS.. json=FILE rows=FILE] [top=..] : result; the winners as data/foclist.json, or the best two of every tree as a list file"""
import sys,json,os,collections;sys.path.insert(0,'.')
import flist
O=flist.O
def cands(files,top,single):
    C=collections.defaultdict(list);S=collections.defaultdict(set);TT=collections.defaultdict(list)
    for n,f in enumerate(files):
        k=collections.Counter()
        for x in flist.rows(f):
            t=x['tree']
            if x['t'] not in TT[t]:TT[t].append(x['t'])
            lim=int(top[min(n,len(top)-1)])
            if k[x['t']]>=lim or not x['L']:continue
            key=tuple(x['L'][:int(O.get('key',30))])
            if key in S[t]:continue
            S[t].add(key);k[x['t']]+=1;C[t].append((f"{x['t']}{n}{x['k']}",x['L']))
    many=json.load(open('data/treetag.json'));import collections as c;N=c.Counter(f for _,f,_,_ in many)
    C={t:L for t,L in C.items() if (N.get(t,1)==1)==single};return C,TT
def where(U,n):
    f=int(O.get('first',0))
    if not f or len(U)<=f:return U
    return U[:f] if n==0 else U[f:] if n==1 else U
def table(R):
    """tree -> [(list, mean over rounds and countries, games)], only games of rounds that the lists share"""
    G=collections.defaultdict(lambda:collections.defaultdict(dict))
    for r in R:G[r['tree']][(r['s'],r['t'])][r['k']]=flist.score(r['Y'])
    T={}
    for t,d in G.items():
        last=max(s for s,_ in d);alive=set.intersection(*[set(v) for (s,_),v in d.items() if s==last]) if d else set();o=[]
        full={k:[v[k]-sum(v[a] for a in alive)/len(alive) for v in d.values() if k in v and alive<=set(v)] for k in {k for v in d.values() for k in v}} if alive else {}
        n=max((len(v) for v in full.values()),default=0)
        T[t]=sorted(((k,sum(v)/len(v),len(v)) for k,v in full.items() if len(v)==n),key=lambda z:-z[1])
    return T
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if '=' not in a]
    if A[0]=='show':
        T=table(flist.rows(A[1]));o={};W=[];gain=[]
        C,D={},{};TT=[{},{}]
        if len(A)>2:C,TT[0]=cands(A[2:],O.get('top','99').split(','),True);D,TT[1]=cands(A[2:],O.get('top','99').split(','),False);C.update(D)
        for t,q in sorted(T.items(),key=lambda z:-(z[1][0][1]-dict((k,v) for k,v,_ in z[1]).get('none',z[1][-1][1]))):
            print(f'{t:34s}',' '.join(f'{k}:{v:+.1f}' for k,v,_ in q[:7]),'games',q[0][2])
            b=[z for z in q if z[0]!='live'][0];d=dict((k,v) for k,v,_ in q)
            for x in('none','live'):
                if x in d:gain.append((x,b[1]-d[x]))
            if C.get(t):
                c=dict(C[t]);o[t]=c.get(b[0],[]);W+=[dict(t=(TT[0].get(t) or TT[1].get(t))[0],k=k,tree=t,v=round(v-b[1],1),L=c[k]) for k,v,_ in q[:3] if k in c][:2]
        if 'json' in O:json.dump(o,open(O['json'],'w'));print(len(o),'trees written',sum(map(len,o.values())),'focuses')
        if 'rows' in O:open(O['rows'],'w').write('\n'.join(map(json.dumps,W))+'\n');print(len(W),'lists written')
        for x in('none','live'):
            g=[v for k,v in gain if k==x]
            if g:print(f'best list against {x}: {sum(g)/len(g):+.1f} % in {len(g)} trees that still had it in the last round')
        sys.exit()
    out,b,y,S,K,*F=A;S=list(map(int,S.split(',')));K=list(map(int,K.split(',')));C,TT=cands(F,O.get('top','4').split(','),O.get('trees','single')=='single');y=y.split(',')
    if 'use' in O:C={t:l for t,l in C.items() if t in O['use'].split(',')}
    L={t:dict(l) for t,l in C.items()};H=[f'#h{h}' for h in O['hold'].split(',')] if 'hold' in O else []
    alive={t:[k+h for k,_ in l for h in ['']+H]+['none','live'] for t,l in C.items()}   # hold=24.8,12 : every list also with the rule 'no focus while Political Power is worth more than this'
    for n,s in enumerate(S):
        done={(r['t'],r['k'],r['s']) for r in flist.rows(out)};J=[]
        for t,ks in alive.items():
            for u in where(TT[t],n):
                for k in ks:
                    if (u,k,s) not in done:J.append(('r',b,u,s,float(y[min(n,len(y)-1)]),None if k=='live' else (t,L[t].get(k.split('#')[0],[]),k)))
        print('round',n+1,len(J),'games',flush=True);flist.run(J,out,b)
        R=[r for r in flist.rows(out) if r['s'] in S[:n+1]];T=table(R)
        for t in alive:
            q=[k for k,_,_ in T.get(t,[]) if k in alive[t]];alive[t]=q[:K[min(n,len(K)-1)]] or alive[t]
    print('done')
