"""prices.py MODDIR YEARS N|TAGS [md203|md] : every law the mod swaps during normal play: Political Power paid against Millennium Dawn's own price"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,glob,json,time,random,collections
sys.path.insert(0,HERE)
from multiprocessing import Pool
def table(root):
    R={}
    for f in glob.glob(root+'/common/ideas/*.txt'):
        d=0;cat=idea=None
        for line in open(f,encoding='utf-8-sig',errors='replace'):
            t=re.sub(r'#.*','',line).strip()
            if d==1 and re.match(r'[\w-]+ = \{',t):cat=t.split()[0]
            elif d==2 and re.match(r'[\w-]+ = \{',t):idea=t.split()[0];R.setdefault(idea,[cat,None])
            elif d==3 and re.match(r'cost = ',t) and idea in R and R[idea][1] is None:
                try:R[idea][1]=float(t.split('= ')[1])
                except ValueError:pass
            d+=t.count('{')-t.count('}')
    return R
def one(a):
    tag,yrs,mod,T,root=a;import run10,world;sys.modules['__main__'].Data=world.Data
    try:
        W=run10.World(run10.SP+root,tag);W.AUTOIMPORT=False;W.HANDOIL=False;m=W.main;out=[]
        def buy(f,body):
            old=set(m.ex['ideas']);pp=m.ex['pp'];fac={c:W.mod(m,c+'_cost_factor') for c in {T[i][0] for i in T if T[i][1]}};g=int(m.v.get('MDAE_goal',0))
            body(f)
            new=[i for i in set(m.ex['ideas'])-old if i in T and T[i][1]]
            if new and pp-m.ex['pp']>0 and g!=140:out.append((g,'+'.join(sorted(new)),round(pp-m.ex['pp'],2),round(sum(T[i][1]*max(1+fac[T[i][0]],0) for i in new),2)))
        W.hooks['MDAE_buy']=buy;run10.loadmod(W,mod);W.run('MDAE_enable',m);lm=[W.G.v['month']]
        def h(W):
            if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
            W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);W.reason=''
        for n in range(int(yrs*52.143)):W.step_week(h)
        return tag,out
    except Exception as e:
        import traceback;return tag,traceback.format_exc()[-300:]
if __name__=='__main__':
    t=time.time();SP=HERE;ROOT=sys.argv[4] if len(sys.argv)>4 else 'md203';T=table(SP+ROOT);G=json.load(open(SP+'gdp0.json'))
    L=sys.argv[3].split(',') if not sys.argv[3].isdigit() else random.Random(3).sample(sorted(G),int(sys.argv[3]))
    ok=collections.Counter();bad=collections.defaultdict(list)
    from stress import prime
    prime(ROOT,[sys.argv[1]])
    with Pool(int(os.environ.get('MDAE_JOBS','4')),maxtasksperchild=8) as p:
        for tag,o in p.imap_unordered(one,[(g,float(sys.argv[2]),sys.argv[1],T,ROOT) for g in sorted(L,key=lambda t:-G[t][0])],1):
            if isinstance(o,str):print('ERROR',tag,o);continue
            for g,i,paid,want in o:
                if abs(paid-want)<=0.011*max(1,want/100):ok[g]+=1
                else:bad[g,i].append((tag,paid,want))
    print(sum(ok.values())+sum(map(len,bad.values())),'laws bought,',sum(ok.values()),'at exactly the game\'s price; per move',dict(sorted(ok.items())))
    for k,v in sorted(bad.items()):print('  WRONG PRICE move',k[0],k[1],len(v),'times, e.g. (country, paid, game price)',v[:3])
    print('time',round(time.time()-t))
