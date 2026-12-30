import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,time,glob,collections,re
sys.path.insert(0,HERE)
from world import *
from runmod import loadmod
MOD=SP+'out/MD_Auto_Economy'
def run(tag,years,mod=MOD,root='md203',quiet=True,setup=None,auto=False,marks=None):
    W=World(SP+root,tag);W.AUTOIMPORT=auto;W.HANDOIL=auto
    if mod:
        loadmod(W,mod);W.unk.clear();W.unkT.clear();W.warn.clear();W.run('MDAE_enable',W.main)
    if setup:setup(W)
    out=[summary(W)];run.lm=0
    if not quiet:print(tag,0,short(W))
    for w in range(int(years*52.143+.5)):
        def h(W):
            if not mod:return
            if W.G.v['month']!=run.lm:
                run.lm=W.G.v['month'];W.tmp.clear();W.run('MDAE_monthly_report',W.main)
            W.tmp.clear();W.reason='mod';W.run('MDAE_weekly',W.main);W.reason=''
        W.step_week(h)
        if (w+1)%52==0:
            s=summary(W);out.append(s)
            if not quiet:print(tag,(w+1)//52,short(W))
    return W,out
def short(W):
    v=W.main.v;m=W.main;b=collections.Counter()
    for s in m.ex['states']:b.update(s.ex['b'])
    k=5200/max(v['gdp_total'],.05)
    law=lambda n:int(v.get(n,0))
    cyc=[x for x in('depression','recession','stagnation','stable_growth','fast_growth','economic_boom') if x in m.ex['ideas']]
    cor=[x[-2:] for x in m.ex['ideas'] if x.startswith('corruption_level')]
    return (f"gdp {v['gdp_total']:.0f} pc {v['gdp_per_capita']:.1f} prod {v['overall_productivity']:.0f} bal% {v['treasury_rate']*k:.1f} cash% {100*v.get('treasury',0)/v['gdp_total']:.1f} debt% {100*v.get('debt',0)/v['gdp_total']:.0f} int {v['interest_rate']:.1f} inf {v.get('inflation_rate_var',0):.3f} st {W.stab(m):.2f} pp {m.ex['pp']:.0f}+{W.ppday(m):.1f} un {v['total_unemployed_percentage_display']:.2f} tax {v['corporate_tax_rate']:.0f}/{v['population_tax_rate']:.0f} "
     f"civ {W.lvl(m,'industrial_complex'):.0f}({W.availciv(m):.0f}) off {b['offices']} agr {b['agriculture_district']} chp {b['microchip_plant']}+{b['composite_plant']} net {b['internet_station']} rail {b['rail_terminal']} inf {b['infrastructure']} fos {b['fossil_powerplant']} | s{law('social_law')} h{law('health_law')} e{law('education_law')} p{law('police_law')} b{law('bureau_law')} m{law('military_law')} {cyc[0][:6] if cyc else '?'} c{cor[0] if cor else '?'} prot {v.get('protest_strength',0):.0f} fuel {m.ex['fuel']/max(1,W.fuelcap(m)):.2f} dry {m.ex.get('ndry',0)} en {v.get('energy_balance',0)+v.get('free_fossil_powerplants_power',0):.0f}/{v.get('energy_consumption',0):.0f} open {m.v.get('MDAE_open',0):.0f}/{m.v.get('MDAE_open_goal',0):.0f} goal {m.v.get('MDAE_goal',0):.0f} w {m.v.get('MDAE_worth',0):.2f} idle {100*W.idleciv/W.totciv:.0f}% free {m.v.get('MDAE_free',0):.0f} soft {W.tmp.get('mdt_soft',0):.1f} pr {m.v.get('MDAE_print_inc',0)*k:.0f} ppw {m.v.get('MDAE_pp_worth',0):.2f} P{dict(getattr(W,"prot",{}))} imf {dict(W.imfn)}")
if __name__=='__main__':
    t=time.time();mod=MOD
    for a in sys.argv[3:]:
        if a=='none':mod=None
        elif a!='log':mod=a
    W,o=run(sys.argv[1],float(sys.argv[2]),mod,quiet=False)
    print('time',round(time.time()-t,1));print('built',dict(W.built));print('unk',W.unk.most_common(12),W.unkT.most_common(12));print('warn',W.warn.most_common(12))
    if mod:
        acts=collections.Counter(re.sub(r'[-\d.]+','#',l.split(': ',1)[-1])[:90] for _,l in W.logs if 'REPORT' not in l);print(*[f'{n} {a}' for a,n in acts.most_common(60) if 'queued' not in a],sep='\n')
    if 'log' in sys.argv:print(*[f'{d} {l[:150]}' for d,l in W.logs if 'REPORT' not in l and 'queued' not in l][:140],sep='\n')
