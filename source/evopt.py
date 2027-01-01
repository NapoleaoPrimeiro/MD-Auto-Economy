"""evopt.py OUT BUILD TAGS SEEDS YEARS [h=208] [r=2] [only=prefix,prefix] [cap=2] [p=4] [ans=FILE] [root=md203] : what every answer to an event is worth. When an event with several answers reaches the player,
the game is copied once for every answer (and r times with other luck) and every copy plays h weeks on, without new random events. Writes one line per copy."""
import sys,os,json,math,random;sys.path.insert(0,'.')
import world,focusx,warm,focussim
from multiprocessing import Pool
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};H=int(O.get('h',208));RR=int(O.get('r',2));ON=tuple(O.get('only','econvent,internal_factions,corruption,bankruptcy').split(','));CAP=int(O.get('cap',2));ROOT=O.get('root','md203');ANS=json.load(open(O['ans']))['ans'] if 'ans' in O else {}
class Stop(Exception):pass
def one(a):
    out,b,t,s,y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;C={};S={'F':None,'ch':None,'n':0}
    f0=focussim.Focus.event
    def ev(F,*p,**k):S['F']=F;return f0(F,*p,**k)
    def lg(W):return math.log(W.main.v['gdp_total'])
    def ans(i,n):
        F=S['F'];W=F.W
        if S['ch'] or not i.startswith(ON) or C.get(i,0)>=CAP:return ANS.get(i)
        C[i]=C.get(i,0)+1;S['n']+=1;sys.stdout.flush()
        for j in range(RR):
            for k in range(n):
                pid=os.fork()
                if pid==0:
                    S['ch']=dict(t=t,s=s,q=S['n'],i=i,k=k,j=j,d=W.day,c0=W.bkn['collapse']);S['g']=[];S['g0']=lg(W);S['nn']=F.nans[(i,k)];F.rng=random.Random(1000*s+S['n']*10+j);F.fire=lambda *a,**q:None;F.newyear=lambda *a,**q:None;return k
                os.waitpid(pid,0)
        return ANS.get(i)
    focussim.Focus.event=ev;focussim.Focus.ANS=staticmethod(ans);st=world.World.step_week
    def step(W,*p,**k):
        r=st(W,*p,**k);c=S['ch']
        if c:
            w=(W.day-c['d'])//7
            if w%52==0 and w:S['g'].append(round(100*(lg(W)-S['g0']),2))
            if w>=H:
                v=W.main.v;c.update(g=S['g'],ok=S['F'].nans[(c['i'],c['k'])]>S['nn'],pp=round(W.main.ex['pp']),dr=round(v.get('debt',0)/v['gdp_total'],3),st=round(W.stab(W.main),3),co=W.bkn['collapse']-c['c0'],y=round(2000+c['d']/365,1))
                fd=os.open(out,os.O_WRONLY|os.O_APPEND|os.O_CREAT);os.write(fd,(json.dumps(c)+'\n').encode());os._exit(0)
        elif W.day>=y*365:raise Stop
        return r
    world.World.step_week=step
    try:focusx.play(t,y+H/52+.2,'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=s,events=True,root=ROOT)
    except Stop:return t,s,S['n'],''
    except Exception:
        import traceback
        if S['ch']:os._exit(1)
        return t,s,S['n'],traceback.format_exc()[-300:]
    if S['ch']:os._exit(1)   # the game ended before the copy had played long enough
    return t,s,S['n'],''
if __name__=='__main__':
    out,b,T,SD,y=[a for a in sys.argv[1:] if '=' not in a][:5];T=open(T).read().strip() if T.endswith('.txt') else T;warm.warm(focusx.SP+ROOT,mods=(focusx.SP+f'build/{b}/MD_Auto_Economy',))
    with Pool(int(O.get('p',4)),maxtasksperchild=1) as p:
        for r in p.imap_unordered(one,[(out,b,t,int(s),float(y)) for s in SD.split(',') for t in T.split(',')]):print(*r,flush=True)
