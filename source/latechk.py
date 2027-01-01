"""late.py MODDIR YEARS TAGS : the game may refresh modifiers, stability and factory counts only the next day.
Runs every country twice: values refreshed at once / everything the engine calculates frozen during the mod's weekly run"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,re,collections,time,glob,math
sys.path.insert(0,HERE)
from multiprocessing import Pool
import run10,world;sys.modules['__main__'].Data=world.Data
ENG=('num_of_civilian_factories','num_of_military_factories','num_of_factories','num_of_available_civilian_factories','stability','political_power_daily','war_support')
def one(a):
    tag,yr,mod,late=a;ld=run10.loadmod;box={}
    def lm(W,d):
        E=W.engvar;A=W.atvar;om=A['modifier'];oe={n:E[n] for n in ENG if n in E}
        names=set()
        for f in glob.glob(d+'/common/scripted_effects/*.txt'):names|=set(re.findall(r'modifier@(\w+)',open(f,encoding='utf-8-sig').read()))
        W.snap=None;W.most=collections.Counter()
        def mod_(s,b,f):
            if W.snap is not None and s is W.main and b in W.snap:return W.snap[b]
            return om(s,b,f)
        A['modifier']=mod_
        for n,g in oe.items():E[n]=(lambda s,f,n=n,g=g:W.snap['@'+n] if(W.snap is not None and s is W.main) else g(s,f))
        def weekly(f,body):
            if late:W.snap={b:om(W.main,b,f) for b in names};W.snap.update({'@'+n:g(W.main,f) for n,g in oe.items()})
            n0=len(W.logs);body(f);W.snap=None
            k=sum(1 for _,l in W.logs[n0:] if any(w in l for w in('raised','lowered','tax now','changed','adopted','trade law')));W.most[k]+=1
        W.hooks['MDAE_weekly']=weekly;ld(W,d)
    run10.loadmod=lm
    try:
        W,o=run10.run(tag,yr,mod);g=[x['gdp'] for x in o];p=dict(getattr(W,'prot',{}))
        return tag,late,g[-1]/g[0],W.stab(W.main),min(x.get('stab',1) for x in o),p.get('revolts',0),p.get('civil wars',0),100*W.main.v.get('debt',0)/W.main.v['gdp_total'],max(W.most),W.main.ex.get('ndry',0)
    except Exception as e:
        import traceback;return tag,late,traceback.format_exc()[-400:]
    finally:run10.loadmod=ld
if __name__=='__main__':
    t=time.time();J=[(g,float(sys.argv[2]),sys.argv[1],s) for g in sys.argv[3].split(',') for s in(False,True)]
    with Pool(4,maxtasksperchild=8) as p:R=list(p.imap(one,J,chunksize=1))
    S=[0,0];n=0
    for i in range(0,len(R),2):
        a,b=R[i],R[i+1]
        if len(a)<5 or len(b)<5:print(a[0],'ERROR',a[2] if len(a)<5 else b[2]);continue
        n+=1;S[0]+=math.log(a[2]);S[1]+=math.log(b[2]);f=lambda r:f"x{r[2]:.2f} stab {r[3]:.2f} low {r[4]:.2f} revolts {r[5]} wars {r[6]} debt {r[7]:.0f}% most changes in a week {r[8]} dry {r[9]}"
        print(f"{a[0]} at once: {f(a)}  | late: {f(b)}")
    print('mean growth at once x%.3f late x%.3f'%(math.exp(S[0]/n),math.exp(S[1]/n)),'countries',n,'time',round(time.time()-t))
