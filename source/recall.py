"""recall.py BUILD ROOT WEEKS PROCS : every country with and without the record. The record must change nothing in the country, use no command that is unknown, and write numbers that can be read"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys;sys.path.insert(0,HERE)
import world,run10,readlog
from multiprocessing import Pool
OLD={'num_subjects','has_country_leader','has_state_category'}
def one(a):
    b,root,n,t=a
    try:
        sys.modules['__main__'].Data=world.Data;V=[]
        for rec in(0,1):
            world.World.R=dict(world.RULE);W=run10.World(run10.SP+root,t,seed=3);run10.loadmod(W,run10.SP+f'build/{b}/MD_Auto_Economy');m=W.main;m.v['MDAE_game']=321.0;W.run('MDAE_enable',m);lm=[0];unk=set();logs=len(W.logs)
            def h(W):
                if rec:
                    u=dict(W.unk),dict(W.unkT);W.tmp.clear();W.run('MDAE_record_week',m)
                    if W.G.v['month']!=lm[0]:W.tmp.clear();W.run('MDAE_record_month',m)
                    unk.update(k for x,y in((W.unk,u[0]),(W.unkT,u[1])) for k in x if x[k]!=y.get(k,0))
                if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',m)
                W.tmp.clear();W.run('MDAE_weekly',m)
            for _ in range(n):W.step_week(h)
            V.append({k:x for k,x in m.v.items()}|{'pp':m.ex['pp'],'ideas':sorted(m.ex['ideas']),'flags':sorted(m.flags),'acts':sorted(s for _,s in W.logs if 'AUTO ECONOMY' in s)})
        g=next(iter(readlog.read(['\n'.join(s for _,s in W.logs)]).values()))
        d=[k for k in V[0].keys()|V[1].keys() if V[0].get(k)!=V[1].get(k) and k!='MDAE_game'];M=g['month'];need={k for q in __import__('gen10l').V if q[0]=='M' for k,_ in __import__('gen10l').V[q]}
        miss=sorted(need-set.intersection(*(set(x) for x in M.values())));return t,d[:5],sorted(unk),g['bad'],len(M),miss,sum(len(s) for _,s in W.logs if 'MDAEREC' in s)
    except Exception:
        import traceback;return t,['CRASH '+traceback.format_exc()[-300:]],[],0,0,[],0
if __name__=='__main__':
    b,root,n,p=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);T=open('all231.txt').read().replace('\n','').replace(' ','').split(',')
    T=T if len(sys.argv)<6 else sys.argv[5].split(',')
    with Pool(p,maxtasksperchild=8) as q:R=q.map(one,[(b,root,n,t) for t in T],1)
    import collections
    print(b,root,len(R),'countries; changed by the record:',[(r[0],r[1]) for r in R if r[1]][:4],'unknown commands in the record:',dict(collections.Counter(k for r in R for k in r[2])),'unreadable numbers:',sum(r[3] for r in R),'months',min(r[4] for r in R),'-',max(r[4] for r in R),'numbers missing',{r[0]:r[5] for r in R if r[5]} if sum(bool(r[5]) for r in R)<6 else collections.Counter(k for r in R for k in r[5]))
