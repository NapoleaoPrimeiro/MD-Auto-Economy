"""evstat.py BUILD TAGS SEEDS YEARS : which events come how often to the player's country, in games with random events"""
import sys,collections;sys.path.insert(0,'.')
import world,focusx,warm,focussim
from multiprocessing import Pool
def one(a):
    b,t,s,y=a;sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;H={};f0=focussim.Focus.event
    def ev(F,*p,**k):H['F']=F;return f0(F,*p,**k)
    focussim.Focus.event=ev;r=focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events=True);focussim.Focus.event=f0;F=H['F'];return dict(F.nev),{i:len(F.CE[i][2]) for i in F.CE}
if __name__=='__main__':
    b,T,S,y=sys.argv[1:5];warm.warm(mods=(focusx.SP+f'build/{b}/MD_Auto_Economy',));N=collections.Counter();O={};A=[(b,t,s,y) for t in T.split(',') for s in S.split(',')];G=collections.Counter()
    with Pool(4,maxtasksperchild=1) as p:
        for n,o in p.imap(one,A):
            N.update(n);O.update(o);G.update(n.keys())
    print(len(A),'games of',y,'years');
    for i,n in N.most_common(90):print(f'{i:40s} {n/len(A)/float(y)*10:6.2f} per ten years, in {G[i]:2d} games, options {O.get(i)}')
