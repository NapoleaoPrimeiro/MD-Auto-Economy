"""logs.py BUILD TAG SEED YEARS [filter] [n=80] : the mod's own log"""
import sys;sys.path.insert(0,'.')
import world,focusx,re
O={k:v for k,v in (a.split('=',1) for a in sys.argv if '=' in a)};A=[a for a in sys.argv[1:] if '=' not in a];b,t,s,y=A[:4];q=A[4] if len(A)>4 else ''
sys.modules['__main__'].Data=world.Data;world.World.R=dict(world.RULE);world.World.R['fdiopt']={};focusx.WSEED=True;K=[None];st=world.World.step_week
def step(W,*p,**k):K[0]=W;return st(W,*p,**k)
world.World.step_week=step;focusx.play(t,float(y),'wise',mod=focusx.SP+f'build/{b}/MD_Auto_Economy',seed=int(s),events='events' in sys.argv,root=O.get('root','md203'))
L=[(d,l) for d,l in K[0].logs if re.search(q,l)]
for d,l in L[:int(O.get('n',80))]:print('%.2f'%(2000+d/365),l.split(': ',1)[-1][:170])
