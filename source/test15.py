"""Exercise the 1.5 buttons and dockyard accounting in the generated scripts."""
import json
import math
import re
import sys
from pathlib import Path

from pdx import Fr, parse
from stress import prep, world

base = Path(__file__).resolve().parent
build = sys.argv[1] if len(sys.argv) > 1 else 'ZB'
root = sys.argv[2] if len(sys.argv) > 2 else 'md203'
mod = base / 'build' / build / 'MD_Auto_Economy'
effects = (mod / 'common/scripted_effects/MDAE_effects.txt').read_text()
names = set(re.findall(r'took the special decision (\w+)', effects))
ids = json.loads((base / 'natids.json').read_text())
assert len(names) == int(json.loads((base / 'data/numbers.json').read_text())['NNAT'])
assert names <= ids.keys() and len(ids) == len(set(ids.values()))
assert {'MER_request_mercosur_' + kind + '_membership' for kind in ('full','associate')} <= names
for site in ('gurara', 'kashimbila', 'mambilla', 'zungeru'):
    name = f'NIG_construct_the_{site}_hydroelectric_power_plant'
    body = effects.split('activate_decision = '+name,1)[1].split('log =',1)[0]
    assert 'set_country_flag = MDAE_n_'+str(ids[name]+1000) in body, name
print(len(names), 'decisions, unique IDs, Mercosur requests and dam flags verified')

R = prep()
buttons = parse((mod / 'common/decisions/MDAE_decisions.txt').read_text())[0][2]
buttons = {k: {a:v for a,_,v in b} for k,_,b in buttons if isinstance(b,list)}

def press(name):
    button = buttons['MDAE_'+name]
    w.tmp.clear()
    for k in ('visible','available'):
        if k in button:
            assert w.trig(button[k],w.consts)(Fr(m)), (name,k)
    w.eff(button['complete_effect'],w.consts)(Fr(m))

def setup():
    global w,m
    w = world(R,'BRA',str(mod),root=root)
    m = w.main
    m.flags['MDAE_settings'] = (1.,1e9)
    m.v['MDAE_mode'] = 2.

setup()
press('nation_stop')
assert 'MDAE_no_nation' in m.flags
w.tmp.clear()
w.run('MDAE_try_nation',m)
assert 'mdt_nat_best' not in w.tmp
press('nation_go')
w.tmp.clear()
w.run('MDAE_try_nation',m)
assert 'mdt_nat_best' in w.tmp
print('Special decisions pause and resume correctly')

for pause, initial, opt_in, expected in (
        (False,3,False,True), (True,3,False,False),
        (False,0,False,False), (False,0,True,True),
        (False,6,False,False)):
    setup()
    for state in m.ex['states']:
        state.ex['b']['dockyard']=state.ex['b']['arms_factory']=0
    coast=next(s for s in m.ex['states'] if s.id in w.coastset())
    coast.ex['b'].update(dockyard=initial, arms_factory=20)
    coast.ex['extra']+=25
    w.mdirty=True
    if opt_in:
        press('docks_on')
        assert 'MDAE_docks' in m.flags
    if pause:
        press('docks_stop')
        assert 'MDAE_no_docks' in m.flags
    w.tmp.clear()
    # Brazil starts with a large deficit. Set the same healthy budget on every
    # read so the peacetime spending brake is independent of the fleet test.
    def healthy_budget(frame, body):
        body(frame)
        w.tmp.update(mdt_soft=5.,mdt_brake=0.)
    w.hooks['MDAE_read']=healthy_budget
    w.cE.clear()
    w.run('MDAE_build',m)
    docks=[s for s,b,_ in w.queue if b=='dockyard']
    assert bool(docks)==expected, (pause,initial,opt_in,w.ordered)
    assert all(s.id in w.coastset() for s in docks)
    if pause:
        press('docks_go')
        assert 'MDAE_no_docks' not in m.flags
    if opt_in:
        press('docks_off')
        assert 'MDAE_docks' not in m.flags
    if not docks:continue
    labor=m.v['MDAE_open_work']
    per=m.v['workers_per_dockyard_display']
    assert per>0
    w.tmp.clear()
    w.run('MDAE_track',m)
    assert m.v['MDAE_open_docks']==len(docks)
    assert math.isclose(m.v['MDAE_open_work'],labor,abs_tol=0.001)
    docks[0].ex['b']['dockyard']+=1
    w.tmp.clear()
    w.run('MDAE_track',m)
    assert m.v['MDAE_open_docks']==len(docks)-1
    assert math.isclose(m.v['MDAE_open_work'],labor-per,abs_tol=0.001)
print('Dockyard threshold, opt-in, pause, target, coast and workforce accounting verified')

# Evaluate the generated cost block for an eligible Shikoku project in isolation.
# The base cost is 7.5 billion. Its bundled storage must not set a payment flag
# in the caller, or the next project might use the same exemption.
w = world(R,'JAP',str(mod),root=root)
decision_id=str(1000+ids['JAP_gx_shikoku_solar_storage'])
candidates=[]
for name,(blocks,_) in w.E.items():
    if not re.fullmatch(r'MDAE_nat_\d+',name):continue
    for k,_,body in blocks:
        if k!='if':continue
        if any(a=='set_temp_variable' and ('mdt_id','=',decision_id) in v for a,_,v in body):
            candidates.append(body)
assert len(candidates)==1
cost=[e for e in candidates[0] if e[0] not in ('limit','MDAE_nat_judge')]
for initial in (None,0.,1.):
    w.tmp.clear()
    if initial is not None:w.tmp['skip_payment']=initial
    w.eff(cost,w.consts)(Fr(w.main))
    assert w.tmp['mdt_lump']==7.5 and w.tmp.get('skip_payment')==initial, w.tmp
print('Japan project cost and payment isolation verified')
