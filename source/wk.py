"""wk.py FILE REF : for every country the mean growth (x after 1,3,5,10 years) of every way of playing, and how much better than REF"""
import sys,json,math,collections
G=collections.defaultdict(lambda:collections.defaultdict(list))
for l in open(sys.argv[1]):
    r=json.loads(l)
    if 'err' in r:print('ERR',r['t'],r['m'],r['err'][-200:]);continue
    G[r['t']][r['m']].append(r)
ref=sys.argv[2]
gm=lambda R,y:math.exp(sum(math.log(r['Y'][y][0]/r['Y'][0][0]) for r in R if len(r['Y'])>y)/max(sum(len(r['Y'])>y for r in R),1))
for t,M in G.items():
    print(t,'GDP %.1f'%M[ref][0]['Y'][0][0] if ref in M else '',' | '.join(f"{m} "+'/'.join('%.1f'%gm(R,y) for y in(1,3,5,10))+(' = %.2f'%(gm(R,10)/gm(M[ref],10)) if m!=ref and ref in M else '')+f" debt5 {sorted(r['Y'][5][1] for r in R)[len(R)//2]:.2g} coll {sum(1 for r in R if (r.get('bk') or {}).get('collapse'))}/{len(R)}" for m,R in M.items()))
