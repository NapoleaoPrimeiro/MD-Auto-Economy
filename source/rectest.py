"""rectest.py OUTDIR BUILD TAG YEARS [more] : plays a country in the simulator with the record switched on and writes a game.log and an error.log that look like those of the game,
with noise from other countries around it. Also keeps the true numbers in truth.json"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,json,random;sys.path.insert(0,HERE)
import run10,world
sys.modules['__main__'].Data=world.Data
NAME={'BRA':'Brazil','EST':'Estonia','POL':'Republic of Poland (Third)','GER':'Germany'}
def play(out,build,tag,years,game=None,start=0,tail='',root='md203'):
    os.makedirs(out,exist_ok=True);R=random.Random(5);W=run10.World(run10.SP+root,tag,seed=1);run10.loadmod(W,run10.SP+f'build/{build}/MD_Auto_Economy');m=W.main
    if game:m.v['MDAE_game']=float(game)
    W.unk.clear();W.unkT.clear();L=[];truth=[];c=[75600];n=[0]
    def put(x,d=None):c[0]+=R.randint(0,3);t=c[0]%86400;L.append(f'[{t//3600:02}:{t//60%60:02}:{t%60:02}][{int(W.G.v["year"])}.{int(W.G.v["month"]):02}.{1+W.day%28:02}.01][effectimplementation.cpp:{R.randint(100,9999)}]: '+x)
    def flush():
        for _,s in W.logs[n[0]:]:
            s=s.replace('name='+tag,'name='+NAME[tag])
            put(s if s.startswith('MDAEREC') else f'{1+W.day%28}:00, {1+W.day%28} January, {int(W.G.v["year"])}: '+s)
        n[0]=len(W.logs)
    put('7:00, 1 January, 2000: '+NAME[tag]+': focus '+tag+'_before_everything')
    W.run('MDAE_enable',m);flush();lm=[0];world_=[c_ for c_ in W.C.values()] if hasattr(W,'C') else []
    for w in range(int(years*52.143+.5)):
        def h(W):
            W.reason='mod';W.tmp.clear();W.run('MDAE_record_week',m);flush();W.tmp.clear();W.run('MDAE_weekly',m)
            if W.G.v['month']!=lm[0]:
                lm[0]=W.G.v['month'];W.tmp.clear();W.run('MDAE_record_month',m);truth.append([W.G.v['year'],W.G.v['month'],m.v['gdp_total'],m.v.get('debt',0),W.stab(m),W.ex_pp() if hasattr(W,'ex_pp') else m.ex['pp'],m.v.get('MDAE_mode',0)]);W.tmp.clear();W.run('MDAE_monthly_report',m)
            W.reason='';flush()
            for _ in range(R.randint(0,6)):put(f'1:00, 1 January, 2000: {R.choice(["France","Poland","Brazilian Rebels","Peru"])}: focus X_{R.randint(1,999)}')
            if w%20==3:put(f'1:00, 1 January, 2000: {NAME[tag]}: Decision my_decision_{w}')
            if w%30==4:put(f'1:00, 1 January, 2000: {NAME[tag]}: focus {tag}_focus_{w}')
        W.step_week(h)
    open(out+'/game.log','w',encoding='utf-8',newline='\r\n').write('\n'.join(L)+'\n'+tail)
    open(out+'/error.log','w',encoding='utf-8',newline='\r\n').write("[21:00:01][no_game_date][trigger.cpp:510]: Invalid trigger 'abc' in common/scripted_effects/MDAE_effects.txt line : 30\n[21:00:02][no_game_date][x.cpp:1]: something else in common/ideas/GER.txt\n[21:00:03][no_game_date][file.cpp:1]: C:/Users/"+os.environ.get('USER','root')+"/Documents/mod/MD_Auto_Economy/events/MDAE_events.txt broken\n")
    json.dump(dict(game=int(m.v['MDAE_game']),truth=truth,lines=len(L),unk=dict(W.unk),unkT={k:v for k,v in W.unkT.items() if 'MDAE' in k or k in('has_civil_war','is_ai','is_subject','has_capitulated')}),open(out+'/truth.json','w'))
    return W,L,truth
if __name__=='__main__':
    a=sys.argv;W,L,t=play(a[1],a[2],a[3],float(a[4]));print(len(L),'lines',os.path.getsize(a[1]+'/game.log')//1000,'kB game',int(W.main.v['MDAE_game']),'months',len(t));print({k:v for k,v in json.load(open(a[1]+'/truth.json')).items() if k.startswith('unk')})
