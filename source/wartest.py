"""wartest.py BUILD [md] : the planned war, step by step, without playing years: the year, war and peace are set by hand, every button is pressed and every answer chosen"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json;sys.path.insert(0,HERE)
import run10,world;from pdx import parse,Fr
sys.modules['__main__'].Data=world.Data
B=sys.argv[1];root=sys.argv[2] if len(sys.argv)>2 else 'md203';D=run10.SP+f'build/{B}/MD_Auto_Economy'
W=run10.World(run10.SP+root,'POL',seed=1);WAR=[False];SUR=[0.0]
W.triggers['has_war']=lambda o,v,c:(lambda f:WAR[0]==(v=='yes'))
W.triggers['surrender_progress']=lambda o,v,c:(lambda f:SUR[0]>float(v) if o=='>' else SUR[0]<float(v))
WG=set();JU=set();STR={}   # which countries hold a reason for war, justify one, and how strong they are
W.triggers['has_wargoal_against']=lambda o,v,c:(lambda f:f.s in WG);W.triggers['is_justifying_wargoal_against']=lambda o,v,c:(lambda f:f.s in JU)
def sr(o,v,c):
    d={a:(p,z) for a,p,z in v};assert d['tag'][1]=='ROOT' and d['ratio'][0]=='>',v;return lambda f:STR.get(f.s,0)>float(d['ratio'][1])
W.triggers['strength_ratio']=sr
W.triggers['has_war_with']=lambda o,v,c:(lambda f:f.s in ATWAR);ATWAR=set()
run10.loadmod(W,D);m=W.main;W.unk.clear();W.unkT.clear();W.run('MDAE_enable',m)
EV={};BT={}
for k,_,b in parse(open(D+'/events/MDAE_events.txt').read()):
    if k=='country_event':EV[next(z for a,_,z in b if a=='id')]=[z for a,_,z in b if a=='option']
for k,_,b in parse(open(D+'/common/decisions/MDAE_decisions.txt').read())[0][2]:
    if isinstance(b,list):BT[k]={a:z for a,_,z in b}
def run(b):W.tmp.clear();W.eff(b,W.consts)(Fr(m))
def ok(b):return bool(W.trig(b,W.consts)(Fr(m)))
def press(n):
    b=BT[n];assert ok(b['visible']),n+' is not shown'
    if 'available' in b and not ok(b['available']):return False
    run(b['complete_effect']);return True
def shown():return sorted(n for n in BT if n.startswith('MDAE_war') and ok(BT[n]['visible']))
def week():
    n=dict(W.events);W.tmp.clear();W.run('MDAE_war_plan',m);return [i for i in EV if W.events[i]>n.get(i,0)]
def answer(i,k):run([z for z in EV[i][k-1] if z[0]!='name'])
V=lambda n:int(W.main.v.get('MDAE_'+n,0));year=lambda y:W.G.v.__setitem__('year',float(y));mode=lambda n:m.v.__setitem__('MDAE_mode',float(n));R=[]
def T(what,got,want):R.append(got==want);print('ok  ' if got==want else 'BAD ',what,'' if got==want else f'got {got} instead of {want}')
m.flags['MDAE_settings']=(1.0,1e9);W.ENEMY=0.0
for g,gn in((1,'growth'),(0,'balanced')):
    print('goal before the war:',gn);year(2000);mode(g)
    T('only the button to plan a war is there',shown(),['MDAE_war_set']);press('MDAE_war_set');T('war in ten years',V('war_year'),2010)
    T('the other three buttons are there',shown(),['MDAE_war_later','MDAE_war_none','MDAE_war_sooner'])
    press('MDAE_war_later');press('MDAE_war_later');press('MDAE_war_sooner');T('later, later, sooner',V('war_year'),2011)
    for y in range(2000,2005):year(y);T(f'{y}: nothing happens',(week(),V('mode')),([],g))
    year(2005);T('2005: window and army',(week(),V('mode')),(['mdae.2'],2));T('only once',week(),[])
    answer('mdae.2',2);T('one more year: goal back, war 2012',(V('mode'),V('war_year')),(g,2012));T('still 2005: nothing',(week(),V('mode')),([],g))
    year(2006);T('2006: window and army',(week(),V('mode')),(['mdae.2'],2));answer('mdae.2',1);T('fine: army',V('mode'),2)
    mode(g);T('the player takes the old goal back: the mod leaves it',(week(),V('mode')),([],g));mode(2)
    for _ in range(3):press('MDAE_war_later')
    T('war three years later: old goal comes back',(week(),V('mode'),V('war_year')),([],g,2015));year(2009);T('2009: window and army',(week(),V('mode')),(['mdae.2'],2))
    press('MDAE_war_none');T('no war any more: old goal',(V('mode'),V('war_year'),week()),(g,0,[]))
    press('MDAE_war_set');[press('MDAE_war_sooner') for _ in range(20)];T('not earlier than this year',V('war_year'),2009);T('a war this year: at once',(week(),V('mode')),(['mdae.2'],2))
    WAR[0]=True;W.ENEMY=0.9;T('war: no second window',week(),[]);year(2010);T('war goes on after its year: stays army',(week(),V('mode'),V('war_year')),([],2,2009))
    WAR[0]=False;W.ENEMY=0.0;T('peace: the last window',(week(),V('mode'),V('war_year')),(['mdae.3'],2,0));answer('mdae.3',1);T('stay',V('mode'),2);answer('mdae.3',2);T('back',V('mode'),g);T('then quiet',week(),[])
print('attacked without a plan');year(2003);mode(1);WAR[0]=True;W.ENEMY=0.3
T('small war: no window',week(),[]);W.ENEMY=0.6;T('serious war: window, goal not changed yet',(week(),V('mode')),(['mdae.1'],1));T('only once in this war',week(),[])
answer('mdae.1',3);T('keep growing',V('mode'),1);answer('mdae.1',2);T('balanced',V('mode'),0);answer('mdae.1',1);T('army, war noted for next year',(V('mode'),V('war_year')),(2,2004))
year(2005);T('war still on in 2005: army stays',(week(),V('mode')),([],2));WAR[0]=False;T('peace: old goal offered',week(),['mdae.3']);answer('mdae.3',2);T('balanced is back (the goal when army was chosen)',V('mode'),0)
year(2003);WAR[0]=False;week();mode(1);WAR[0]=True;T('next war: asked again',week(),['mdae.1']);WAR[0]=False;week();WAR[0]=True;W.ENEMY=0.1;SUR[0]=0.2;T('losing land against a weak enemy: window',week(),['mdae.1'])
for g in(0,2):WAR[0]=False;week();mode(g);WAR[0]=True;T(f'no window with goal {g}',week(),[])
WAR[0]=False;SUR[0]=0.0
print('army from the start');year(2000);mode(2);press('MDAE_war_set');year(2006);T('no window',(week(),V('mode')),([],2));year(2011);T('after it: no window, stays army',(week(),V('mode'),V('war_year')),([],2,0))
print('signs of a coming war');year(2003);m.v['MDAE_war_year']=0.0;m.flags.pop('MDAE_war_ready',None)
O=[s for s in W.tags.values() if s is not m and s.kind=='c'][:2];print('   other countries here',[next(t for t,s in W.tags.items() if s is x) for x in O]);A,B_=O
def signs():
    n=dict(W.events);W.tmp.clear();W.run('MDAE_war_signs',m);return [i for i in EV if W.events[i]>n.get(i,0)]
def foe():return next((s for s in O if W.ids.get(int(m.v['MDAE_foe'])) is s or W.ids.get(m.v['MDAE_foe']) is s),None)
for g in(1,0):
    for s in O:[s.flags.pop(k) for k in list(s.flags) if 'MDAE_warned' in k]
    WG.clear();JU.clear();ATWAR.clear();mode(g);T(f'goal {g}: no sign, nothing',(signs(),foe()),([],None))
    WG.add(A);STR[A]=0.2;T('weak country with a reason: only in the panel',(signs(),foe() is A),([],True))
    STR[A]=0.9;T('strong country: window',(signs(),foe() is A),(['mdae.4'],True));T('not every week',signs(),[])
    JU.add(B_);STR[B_]=0.7;T('a second one justifies: its own window',(signs(),foe() is not None),(['mdae.4'],True));T('then quiet',signs(),[])
    answer('mdae.4',2);T('keep my goal',(V('mode'),V('war_year')),(g,0));answer('mdae.4',1);T('army, war noted for next year',(V('mode'),V('war_year')),(2,2004));T('no window with the goal army',(signs(),week()),([],[]))
    ATWAR.update(O);T('at war with both: no longer a sign',(signs(),foe()),([],None));ATWAR.clear();WG.clear();JU.clear();T('reasons gone: panel empty',(signs(),foe()),([],None))
    year(2005);T('the war did not come: old goal offered',week(),['mdae.3']);answer('mdae.3',2);T('back',(V('mode'),V('war_year')),(g,0));year(2003)
for s in O:[s.flags.pop(k) for k in list(s.flags) if 'MDAE_warned' in k]
WG.add(A);mode(2);T('goal army from the start: no window, but in the panel',(signs(),foe() is A),([],True));mode(1);T('then growth: now the window',signs(),['mdae.4'])
m.v['MDAE_war_year']=2030.0;answer('mdae.4',1);T('a plan for 2030 comes forward',(V('war_year'),week(),V('mode')),(2004,[],2));m.v['MDAE_war_year']=0.0;m.flags.pop('MDAE_war_ready',None);WG.clear()
print('a game that began with 1.2');m.v['MDAE_version']=130.0;m.v.pop('MDAE_war_year',None);mode(1);e=V('end_year');T('the button is there without the variable',shown(),['MDAE_war_set'])
W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',m);T('goal kept, new number, no war',(V('mode'),V('version')>=140,V('war_year')),(1,True,0))
m.v['MDAE_war_year']=2015.0;W.tmp.clear();W.run('MDAE_disable',m);W.tmp.clear();W.run('MDAE_enable',m);T('off and on again: the planned war stays',V('war_year'),2015)
print('unknown names',dict(W.unk),dict(W.unkT));print(len(R),'tests, wrong:',R.count(False));sys.exit(R.count(False)>0)
