import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,time,glob
sys.path.insert(0,HERE)
from world import *
def loadmod(W,d):
    for k,D in(('scripted_effects',W.E),('scripted_triggers',W.T)):
        for f in sorted(glob.glob(d+'/common/'+k+'/*.txt')):W.loadfile(f,D)
def run(tag,years,mod,root='md203',every=1,quiet=False,hook=None,setup=None,hand=True):
    W=World(SP+root,tag);W.AUTOIMPORT=True;W.HANDOIL=hand
    if setup:setup(W)
    if mod:
        loadmod(W,mod);W.unk.clear();W.unkT.clear()
        W.run('MDAE_enable',W.main)
    if not quiet:print(tag,'start',summary(W))
    out=[summary(W)];lastm=W.G.v['month']
    for w in range(int(years*52.14)):
        def h(W):
            if mod:
                W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',W.main);W.reason=''
            if hook:hook(W)
        W.step_week(h)
        if (w+1)%int(52.14*every)==0:
            s=summary(W);out.append(s)
            if not quiet:print(tag,W.year+W.day//365,s,'idle civ',round(100*W.idleciv/W.totciv),'% q',len(W.queue))
    return W,out
if __name__=='__main__':
    t=time.time();mod=sys.argv[3] if len(sys.argv)>3 else HERE+'out/MD_Auto_Economy'
    W,o=run(sys.argv[1],float(sys.argv[2]),mod if mod!='none' else None)
    print('time',round(time.time()-t,1));print('built',dict(W.built));print('unk',W.unk.most_common(12),W.unkT.most_common(12));print('warn',W.warn.most_common(12))
    acts=collections.Counter(re.sub(r'[-\d.]+','#',l.split(':',1)[-1])[:110] for _,l in W.logs);print(*[f'{n} {a}' for a,n in acts.most_common(45)],sep='\n')
