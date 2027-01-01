"""trapscan.py [root=md203] [list=data/foclist.json] [REGEX] : listed focuses whose reward changes, for good, a modifier that matches (default: workers that buildings need), with the sign; ideas added minus ideas removed, and variables of dynamic modifiers"""
import sys,json,re,collections;sys.path.insert(0,'.')
import focusdata,focsafe,world
O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);A=[a for a in sys.argv[1:] if '=' not in a];R=O.get('root','md203');RX=re.compile(A[0] if A else r'worker\w*_modifier$')
N=focsafe.NAMES;_,X=focusdata.load(focsafe.SP+R);import pdx,glob
def rd(f):return pdx.parse(open(f,encoding='utf-8-sig',errors='ignore').read())
ID={}
def num(z,c):
    if isinstance(z,list):return None
    z=c.get(z,z)
    try:return float(z)
    except (TypeError,ValueError):return None
for f in glob.glob(R+'/common/ideas/*.txt'):
    try:b=rd(f)
    except Exception as e:print(f,e);continue
    c={k:v for k,_,v in b if isinstance(k,str) and k[:1]=='@'}
    for k,_,v in b:
        if k=='ideas' and isinstance(v,list):
            for _,_,g in v:
                if isinstance(g,list):
                    for n,_,q in g:
                        if isinstance(q,list):
                            for a,_,m in q:
                                if a=='modifier' and isinstance(m,list):ID.setdefault(n,{}).update({x:num(y,c) for x,_,y in m if num(y,c) is not None})
def ideas(v):
    return [v] if isinstance(v,str) else [(k if z is None else k) if isinstance(k,str) else z for k,_,z in v]
def walk(b,o):
    for k,_,v in b or ():
        if k in('add_ideas','add_idea') :
            for i in ideas(v):o.append((+1,i,0))
        elif k in('remove_ideas','remove_idea'):
            for i in ideas(v):o.append((-1,i,0))
        elif k=='swap_ideas' and isinstance(v,list):
            d={a:z for a,_,z in v};o.append((-1,d.get('remove_idea'),0));o.append((+1,d.get('add_idea'),0))
        elif k=='add_timed_idea' and isinstance(v,list):
            d={a:z for a,_,z in v};o.append((+1,d.get('idea'),d.get('days')))
        elif k in('add_to_variable','subtract_from_variable') and isinstance(v,list):
            for a,_,z in v:
                if isinstance(a,str) and RX.search(a):
                    w=num(z,{})
                    if w is not None:o.append((1 if k[0]=='a' else -1,'var '+a,w))
        elif isinstance(v,list):walk(v,o)
    return o
if __name__=='__main__':
    L=json.load(open(O.get('list','data/foclist.json')));T=[]
    for t,l in sorted(L.items()):
        for p,i in enumerate(l):
            if i not in X:continue
            d=collections.Counter();h=[]
            for s,n,z in walk(X[i]['rw'] if isinstance(X[i]['rw'],list) else [],[]):
                if isinstance(n,str) and n[:4]=='var ':d[n[4:]]+=s*z;continue
                for m,w in ID.get(n,{}).items():
                    if RX.search(m) and not z:d[m]+=s*w
            d={m:round(w,3) for m,w in d.items() if abs(w)>1e-6}
            if d:T.append((sum(d.values()),t,p+1,len(l),N.get(i,i),i,d))
    for s,t,p,n,nm,i,d in sorted(T,key=lambda z:-z[0]):
        if s>0 or 'all' in O:print(f'{s:+.2f} {t[:16]:16s} {p:3d}/{n:<3d} {nm[:38]:38s} {i[:34]:34s} {d}')
    print(len(T),'listed focuses change it,',sum(z[0]>0 for z in T),'for the worse')
