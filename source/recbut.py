"""recbut.py BUILD [md] : when the mod writes its record and when not: automation off, on, record stopped and started again, computer player, capitulated, one world table a year"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys;sys.path.insert(0,HERE)
import run10,world,collections;from pdx import parse,Fr
sys.modules['__main__'].Data=world.Data
B=sys.argv[1];root=sys.argv[2] if len(sys.argv)>2 else 'md203';D=run10.SP+f'build/{B}/MD_Auto_Economy'
W=run10.World(run10.SP+root,'POL',seed=1);AI=[False];CAP=[False]
W.triggers['is_ai']=lambda o,v,c:(lambda f:AI[0]==(v=='yes'));W.triggers['has_capitulated']=lambda o,v,c:(lambda f:CAP[0]==(v=='yes'))
run10.loadmod(W,D);m=W.main
ON={k:next(z for a,_,z in b if a=='effect') for k,_,b in parse(open(D+'/common/on_actions/MDAE_on_actions.txt').read())[0][2]}
BT={k:{a:z for a,_,z in b} for k,_,b in parse(open(D+'/common/decisions/MDAE_decisions.txt').read())[0][2] if isinstance(b,list)}
def run(b):n=len(W.logs);W.tmp.clear();W.eff(b,W.consts)(Fr(m));return [s for _,s in W.logs[n:]]
def kinds(L):return dict(collections.Counter(s.split(';')[1] for s in L if s.startswith('MDAEREC')))
week=lambda:kinds(run(ON['on_weekly']));month=lambda:kinds(run(ON['on_monthly']));seen=lambda n:bool(W.trig(BT[n]['visible'],W.consts)(Fr(m)));R=[]
def T(what,got,want):R.append(got==want);print('ok  ' if got==want else 'BAD ',what,'' if got==want else f'got {got} instead of {want}')
MON={'G':1,**{f'M{i}':1 for i in range(1,8)}}
a=week();g=m.v.get('MDAE_game',0);T('automation never turned on: a week is written, with a game number',(a,100<=g<=999,g==int(g)),({'G':1,'W':1},True,True))
b=month();c=b.pop('C',0);T('a month, and all countries of the world once',(b,c>1),(MON,True));T('next month: the world not again',month(),MON);T('no start year yet: nothing odd',week(),{'W':1})
W.G.v['year']+=1;T('next year: the world again',month().get('C',0),c);T('the same game number',m.v['MDAE_game'],g)
W.run('MDAE_enable',m);T('turned on: same game number',m.v['MDAE_game'],g);T('week with automation',week(),{'W':1});m.flags['MDAE_settings']=(1.0,1e9)
T('the button to stop is there',(seen('MDAE_record_stop'),seen('MDAE_record_go')),(True,False));run(BT['MDAE_record_stop']['complete_effect']);T('stopped: nothing is written',(week(),month()),({},{}));T('the button to go on is there',(seen('MDAE_record_stop'),seen('MDAE_record_go')),(False,True))
n=len(W.logs);W.run('MDAE_enable',m);T('turned on again while stopped: nothing',kinds([s for _,s in W.logs[n:]]),{})
run(BT['MDAE_record_go']['complete_effect']);W.G.v['year']+=1;b=month();b.pop('C',0);T('started again',(week(),b,m.v['MDAE_game']==g),({'W':1},MON,True))
CAP[0]=True;T('capitulated: still written',week(),{'W':1});CAP[0]=False;AI[0]=True;T('a computer player writes nothing',(week(),month()),({},{}));AI[0]=False
V=run10.World(run10.SP+root,'POL',seed=2);run10.loadmod(V,D);s=set()
for i in range(3):V.main.v.pop('MDAE_game',None);V.run('MDAE_record_game',V.main);s.add(V.main.v['MDAE_game'])
T('another game, another number',len(s|{g})>=3,True)
print(B,root,len(R),'tests, wrong:',R.count(False))
