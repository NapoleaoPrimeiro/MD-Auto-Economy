"""labrun.py LISTS OUT BUILD:SEED.. [years=20] [p=4] [root=md] : every list of the file in its country, in several versions of the mod; show: mean difference to 'base'"""
import sys,json,collections;sys.path.insert(0,'.')
import world,focusx,focpol,flist
from multiprocessing import Pool
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);LF,OUT=A[:2];BS=A[2:];Y=float(O.get('years',20))
def one(a):
    x,b,s=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;focpol.uselist({x['tree']:x['L']})
    try:q,y=flist.game(b,x['t'],s,Y);return dict(t=x['t'],tree=x['tree'],k=x['k'],b=b,s=s,Y=y,nf=q['nf'])
    except Exception as e:return dict(t=x['t'],tree=x['tree'],k=x['k'],b=b,s=s,err=repr(e)[:300])
if __name__=='__main__':
    R=flist.rows(OUT);done={(r['t'],r['k'],r['b'],r['s']) for r in R};J=[(x,b.split(':')[0],int(b.split(':')[1])) for b in BS for x in map(json.loads,open(LF))];J=[j for j in J if (j[0]['t'],j[0]['k'],j[1],j[2]) not in done and ('use' not in O or j[0]['tree'] in O['use'].split(','))]
    if J:
        import warm;warm.warm(focusx.SP+O.get('root','md203'),mods=(focusx.SP+'build/FG/MD_Auto_Economy',))
        with Pool(int(O.get('p',4)),maxtasksperchild=1) as p:
            for r in p.imap_unordered(one,J):open(OUT,'a').write(json.dumps(r)+'\n')
    G=collections.defaultdict(lambda:collections.defaultdict(dict));K=[]
    for r in flist.rows(OUT):
        G[r['tree']][(r['t'],r['b'],r['s'])][r['k']]=r['Y']
        if r['k'] not in K:K.append(r['k'])
    import math
    for t,D in G.items():
        o=[]
        for k in K:
            if k=='base':continue
            z=[[100*math.log(d[k][y]/d['base'][y]) for y in(5,10,15,20) if y<len(d['base'])] for d in D.values() if k in d and 'base' in d]
            if z:o.append(f'{k} '+'/'.join(f'{sum(q)/len(z):+.0f}' for q in zip(*z))+f" ±{(sum((sum(q)/len(q)-sum(map(sum,z))/len(z)/len(z[0]))**2 for q in z)/max(len(z)-1,1)/len(z))**.5:.0f} ({len(z)})")
        print(f'{t[:24]:24s}','  '.join(o))
