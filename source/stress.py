"""stress.py KIND OUT [N] : checks on the finished mod folder build/full, written to OUT
 all     every country of the map, N years: script errors, unknown commands, wrong counts, taxes or laws outside their range
 off     switch on, play a while, switch off: Millennium Dawn's own settings must be exactly as before
 pause   every pause button: the paused part must do nothing
 up      a game with version 0.6 running gets upgraded
 long    35 years: numbers must stay inside what the game can store"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,time,random,re,collections,traceback,os
sys.path.insert(0,HERE)
from multiprocessing import Pool
SP=HERE
NEW=SP+os.environ.get('NEWB','build/full')+'/MD_Auto_Economy';OLD=SP+os.environ.get('OLDB','v06')+'/MD_Auto_Economy'   # OLDB=build/N2 : the released 1.1
def prep():
    import run10,world;sys.modules['__main__'].Data=world.Data;return run10
def drive(R,W,weeks,extra=None,on='MDAE_enabled'):
    lm=[W.G.v['month']]
    def h(W):
        if on not in W.main.flags:return
        if W.G.v['month']!=lm[0]:lm[0]=W.G.v['month'];W.tmp.clear();W.root_scope=W.main;W.run('MDAE_monthly_report',W.main)
        W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',W.main);W.reason=''
    for w in range(weeks):
        W.step_week(h)
        if extra:extra(W,w)
def world(R,tag,mod=NEW,enable=True,root='md203'):
    W=R.World(SP+root,tag);W.AUTOIMPORT=False;W.HANDOIL=False
    R.loadmod(W,mod);W.unk.clear();W.unkT.clear();W.warn.clear()
    if enable:
        W.run('MDAE_enable',W.main)
        if os.environ.get('WARY'):W.main.v['MDAE_war_year']=float(os.environ['WARY'])   # a planned war: the goal changes to army six years before
    return W
BIG=2147483
def health(W,seen):
    v=W.main.v;b=[]
    for k in('corporate_tax_rate','population_tax_rate'):
        if not 0<=v[k]<=50:b.append((k,v[k]))
    for k,x in v.items():
        if isinstance(x,float):
            if x!=x or abs(x)>BIG:b.append(('too big',k))
    for s in W.main.ex['states']:
        for k,x in s.v.items():
            if k.startswith('MDAE_p_') and (x<0 or x>40):b.append((k,x))
    if v['MDAE_open']<0 or v['MDAE_open_power']<0:b.append(('open',v['MDAE_open'],v['MDAE_open_power']))
    real=len(W.queue);mine=v['MDAE_open']+v['MDAE_open_power']
    if abs(real-mine)>2:b.append(('count drift',))
    for x in b:seen[str(x[0])+(' '+str(x[1]) if x[0]=='too big' else '')]+=1
def one(a):
    kind,tag,n,root=a;t=time.time()
    try:
        R=prep();bad=collections.Counter()
        if kind in('all','long'):
            W=world(R,tag,root=root);g0=W.main.v['gdp_total'];drive(R,W,int(n*52.143),lambda W,w:health(W,bad))
            u=dict(W.unk.most_common(6));u.update(W.unkT.most_common(6));wn={k:c for k,c in W.warn.most_common(6) if k!='idea 0.0'}
            return tag,round(W.main.v['gdp_total']/g0,2),dict(bad),u,wn,dict(getattr(W,'prot',{})),round(W.stab(W.main),2),round(time.time()-t,1)
        if kind=='off':
            r=random.Random(tag);W=world(R,tag,enable=False);m=W.main
            A=('automation_population_tax','automation_corporate_tax','automation_budget_bureaucracy','automation_budget_education_budget','automation_budget_social_budget','automation_energy_consumption_policy','automation_combat_foreign_influence','int_auto_accept_investment_flag','int_auto_reject_investment_flag')
            for f in A:
                if r.random()<.5:m.flags[f]=(1.0,1e9)
            m.v['int_reinvest_mode']=float(r.choice([0,1,2]));m.v['automation_pp_reserve']=float(r.choice([0,100]))
            snap=lambda:({f for f in m.flags if not f.startswith('MDAE') and (f.startswith('automation') or f.startswith('int_auto'))},m.v.get('int_reinvest_mode'),m.v.get('automation_pp_reserve'))
            a0=snap();W.run('MDAE_enable',m);drive(R,W,int(n*52));W.tmp.clear();W.run('MDAE_disable',m);a1=snap();left=[f for f in m.flags if f.startswith(('MDAE_off','MDAE_set','MDAE_enabled','MDAE_settings'))]
            return tag,'same' if a0==a1 and not left else ('DIFFERENT',str(a0[0]^a1[0]),a0[1:],a1[1:],left)
        if kind=='pause':
            tag,f=tag.split(':');W=world(R,tag);W.main.flags[f]=(1.0,1e9);k0=len(W.logs);drive(R,W,int(n*52))
            L=collections.Counter(re.sub(r'[-\d.]+','#',l.split(': ',1)[-1])[:60] for _,l in W.logs[k0:] if 'REPORT' not in l)
            return tag+' '+f,dict(L.most_common(40))
        if kind=='up':
            W=world(R,tag,OLD);drive(R,W,int(52*n));o=W.main.v.get('MDAE_total_orders',0);f0={f for f in W.main.flags if f.startswith(('automation','int_auto'))}
            for d in(W.E,W.T):
                for k in[k for k in d if k.startswith('MDAE_')]:del d[k]
            W.cE.clear();W.cT.clear() if hasattr(W,'cT') else None
            R.loadmod(W,NEW);W.unk.clear();W.warn.clear();drive(R,W,int(52*n),lambda W,w:health(W,bad) if w>2 else None)
            return tag,'version',W.main.v.get('MDAE_version'),'orders before',o,'after',W.main.v.get('MDAE_orders'),dict(bad),dict(W.unk.most_common(4)),[l for _,l in W.logs if 'upgraded' in l][:2]
    except Exception:
        return tag,'CRASH',traceback.format_exc()[-500:]
if __name__=='__main__':
    kind,out=sys.argv[1:3];n=float(sys.argv[3]) if len(sys.argv)>3 else 2;root=sys.argv[4] if len(sys.argv)>4 else 'md203'
    G=json.load(open(SP+'gdp0.json'));tags=sorted(G,key=lambda t:-G[t][0]);rnd=random.Random(7)
    if kind=='all':L=tags
    if kind=='long':L=['GER','USA','BRA','NIG','LUX','POL','ETH','SIN']
    if kind=='off':L=rnd.sample(tags,24)
    if kind=='up':L=['GER','USA','BRA','NIG','LUX','POL','TUR','SWE']
    if kind=='pause':L=[f'{t}:{f}' for t in('GER','BRA') for f in('MDAE_no_build','MDAE_no_taxes','MDAE_no_laws','MDAE_no_tricks','MDAE_no_trade','MDAE_no_foreign')]
    if len(sys.argv)>5:L=sys.argv[5].split(',')
    t=time.time()
    with Pool(4,maxtasksperchild=20) as p,open(out+'.tmp','w') as f:
        for r in p.imap_unordered(one,[(kind,x,n,root) for x in L],chunksize=1):f.write(repr(r)+'\n');f.flush()
        f.write(f'time {time.time()-t:.0f}\n')
    import os;os.replace(out+'.tmp',out)
