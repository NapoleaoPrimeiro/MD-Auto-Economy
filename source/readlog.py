"""readlog.py FILE [sim] [seeds=N]   reads the record of a real game: SEND_THIS.zip, its folder, a sitting_*.txt or a whole game.log. Shows it year by year;
with "sim" the simulator plays the same country with the same goal, and the report says where it differs from the real game (so the simulator and the mod can be corrected)"""
import sys,re,os,glob,zipfile,json,collections
def num(x):
    x=re.sub(r'[\s\u00a0,%]','',x);m=re.match(r'^(-?[\d.]+)([KMB]?)$',x)
    try:return float(m[1])*{'':1,'K':1e3,'M':1e6,'B':1e9}[m[2]] if m else None
    except ValueError:return None
def english(l):
    """numbers in the European way (2.188,177) become 2188.177"""
    return l.replace('.','').replace(',','.') if re.search(r'=-?\d{1,3}(\.\d{3})+,\d',l) or (',' in l and not re.search(r'=-?[\d,]*\.\d',l)) else l
def texts(p):
    """the text of every sitting, in order"""
    if p.endswith('.zip'):
        z=zipfile.ZipFile(p);return [z.read(n).decode('utf-8-sig','replace') for n in sorted(z.namelist()) if os.path.basename(n).startswith('sitting_')]
    L=sorted(glob.glob(p+'/sitting_*.txt')) if os.path.isdir(p) else [p];return [open(f,encoding='utf-8-sig',errors='replace').read() for f in L]
def read(T):
    """-> {game:dict(tag,info,month={(year,month):{..}},week=[..],world={(year,tag):{..}},acts=[(year,month,text)],bad=n)}"""
    O={};cur={};last=None;wait=collections.defaultdict(list)
    def game(k,t):return O.setdefault(k,dict(tag=t,info={},month={},week=[],world={},acts=[],goal=[],bad=0,now=(0,0)))
    for t in T:
        for l in t.splitlines():
            i=l.find('MDAEREC;')
            if i<0:
                m=re.search(r'AUTO ECONOMY (REPORT )?(\w+): (.*)',l)
                if m and not m[1]:
                    if m[2] in cur:g=O[cur[m[2]]];g['acts'].append((*g['now'],m[3]))
                    else:wait[m[2]].append(m[3])
                continue
            l=l[i:].strip();p=(l if l[8:9]=='G' else english(l)).split(';')
            if len(p)<7:continue
            kind,n,tag,y,mo,w=p[1],num(p[2]),p[3],num(re.sub(r'\D','',p[4])),num(p[5]),num(p[6]);v={}
            for q in p[7:]:
                k,_,x=q.partition('=');v[k]=x if kind=='G' else num(x)
            if kind=='C':
                if last:O[last]['world'][int(y),tag]=v
                continue
            if not n or y is None:continue
            k=f'{tag}_{int(n)}';g=game(k,tag);cur[tag]=k;last=k;g['now']=(int(y),int(mo));g['bad']+=sum(x is None for x in v.values())
            for x in wait.pop(tag,[]):g['acts'].append((*g['now'],x))
            if kind=='G':g['info'].update(v)
            elif kind=='W':
                g['week'].append((int(y),int(mo),w,v))
                if not g['goal'] or g['goal'][-1][2]!=v.get('mode'):g['goal'].append((int(y),int(mo),v.get('mode')))
            else:g['month'].setdefault((int(y),int(mo)),{}).update(v)
    for g in O.values():   # no weeks in the record: the goal is in the months too
        if not g['goal']:
            for t in sorted(g['month']):
                z=g['month'][t].get('mode')
                if z is not None and (not g['goal'] or g['goal'][-1][2]!=z):g['goal'].append((*t,z))
    return O
KEYS=[('gdp',1,'GDP'),('pc',1,'GDP per person'),('prod',1,'productivity'),('debtp',0,'debt in % of GDP'),('infl',0,'inflation'),('int',0,'interest'),('inc',1,'income'),('exp',1,'spending'),('civ',1,'civilian factories'),('mil',1,'military factories'),('off',1,'offices'),('agr',1,'farms'),
      ('avail',0,'free civilian factories'),('esum',1,'energy made'),('euse',1,'energy used'),('fuel',0,'fuel'),('stab',0,'stability'),('un',0,'unemployment'),('spd',0,'construction speed'),('grow',0,'productivity growth'),('ppd',0,'Political Power a day'),('pt',0,'population tax'),('ct',0,'corporate tax')]
def full(x):
    x=dict(x)
    if x.get('gdp'):x['debtp']=100*x.get('debt',0)/x['gdp']
    return x
def simulate(a):
    """the same country, the same goal and the same plan in the simulator; its record is read with the same reader"""
    tag,years,goals,end,seed,build=a
    import world,focusx,focpol;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);focusx.WSEED=True;st=world.World.step_week;lm=[None];box={}
    def step(W,*p,**k):
        v=W.main.v;y,mo=W.G.v['year'],W.G.v['month'];box['W']=W
        if lm[0] is None:
            if end:v['MDAE_end_year']=float(end)
        for gy,gm,m in goals:
            if (gy,gm)==(int(y),int(mo)) and mo!=lm[0] and m is not None:v['MDAE_mode']=float(m)
        if mo!=lm[0]:lm[0]=mo;t=dict(W.tmp);W.tmp.clear();W.run('MDAE_record_month',W.main);W.tmp.clear();W.tmp.update(t)
        return st(W,*p,**k)
    world.World.step_week=step;focpol.usepanel(True);world.World.ADV=True
    try:focusx.play(tag,years,'wise',mod=focusx.SP+f'build/{build}/MD_Auto_Economy',seed=seed,events=True,root='md203')
    finally:world.World.step_week=st
    return next(iter(read(['\n'.join(s for _,s in box['W'].logs)]).values()))['month']
def compare(g,R):
    """g: the real game, R: simulated months; the middle of the simulated games against the real one"""
    import statistics as S;Y=sorted({y for y,m in g['month']});out=[]
    for k,rel,n in KEYS:
        L=[]
        for y in Y:
            q=next(((y,m) for m in(1,2,3) if (y,m) in g['month']),None)
            if not q:continue
            a=full(g['month'][q]).get(k);b=[full(r[q]).get(k) for r in R if q in r];b=[x for x in b if x is not None]
            if a is None or not b:continue
            b=S.median(b);L.append((y,a,b,(b/a-1 if a else None) if rel else b-a))
        if L:out.append((n,rel,L))
    return out
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='sim' and not x.startswith(('seeds=','build='))];O=read(texts(a[0]))
    for k,g in O.items():
        M=g['month'];T=sorted(M)
        if not T:print(k,'no months yet');continue
        g0=M[T[0]].get('gdp') or 1;print(f"== {g['info'].get('name',g['tag'])} {k}  mod {g['info'].get('version')}  {T[0]} to {T[-1]}, {len(T)} months, {len(g['week'])} weeks, {len(g['acts'])} actions, unreadable numbers {g['bad']}")
        for t in T:
            if t[1]==1 or t==T[-1]:x=full(M[t]);print(f"{t[0]}-{t[1]:02} GDP {x.get('gdp',0):10.1f} {x.get('gdp',0)/g0:6.2f}x  debt {x.get('debtp',0):5.1f}%  infl {100*x.get('infl',0):5.1f}%  int {x.get('int',0):5.1f}  civ {x.get('civn',0):4.0f} mil {x.get('miln',0):4.0f} off {x.get('off',0):4.0f}  stab {x.get('stab',0):.2f}  goal {x.get('mode',0):.0f}")
        print('goals',g['goal']);print('actions',collections.Counter(re.sub(r'-?\d[\d.,]*','#',x[2])[:60] for x in g['acts']).most_common(12))
        if 'sim' in sys.argv:
            from multiprocessing import Pool
            n=int(next((x[6:] for x in sys.argv if x.startswith('seeds=')),4));b=next((x[6:] for x in sys.argv if x.startswith('build=')),'TB');y=(T[-1][0]-T[0][0])+(T[-1][1]-T[0][1]+1)/12
            with Pool(4) as p:R=p.map(simulate,[(g['tag'],y,g['goal'],M[T[0]].get('end'),500+i,b) for i in range(n)],1)
            print('-- simulator against the real game (simulated minus real, January of each year)')
            for nme,rel,L in compare(g,R):print(f'{nme:26}',' '.join(f"{yy}:{'  -  ' if d is None else f'{100*d:+5.0f}%' if rel else f'{d:+6.2f}'}" for yy,_,_,d in L))
