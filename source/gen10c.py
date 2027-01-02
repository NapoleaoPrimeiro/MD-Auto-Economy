"""Part C: the builder and the monthly count"""
from gen10b import *
# code, building, cost (thousands), extra per level, uses a shared slot, number for the panel, name for the log
B=[('civ','industrial_complex',33.15,0,1,1),('off','offices',40,0,1,2),('agr','agriculture_district',15,1.25,1,3),('chp','microchip_plant',45,4,1,4),
('cmp','composite_plant',45,4,1,5),('ref','synthetic_refinery',32,0,1,6),('arm','arms_factory',42,0,1,7),('net','internet_station',5,1.45,0,8),('ral','rail_terminal',4,2.5,0,9),('inf','infrastructure',10,4.5,0,10),('fos','fossil_powerplant',9.5,0,0,11),('sil','fuel_silo',4,0,0,12)]+([('doc','dockyard',45,0,1,13)] if P['docks'] else [])
WORK={'doc':'workers_per_dockyard_display','civ':'workers_per_civ_fac_display','off':'workers_per_office_display','agr':'workers_per_agriculture_district_display','chp':'workers_per_microchip_plant_display','cmp':'workers_per_composite_plant_display','ref':'workers_per_synthetic_refinery_display','arm':'workers_per_mil_fac_display'}
def fits(b,var,n):
    """free slots for building b beyond the orders already open there (var), for up to n open orders"""
    return 'any('+' | '.join(f'{var} == {k} & {{free_building_slots = {{ building = {b} size > {k} include_locked = no }}}}' for k in range(n))+')'
TRACK='''
# Millennium Dawn on older game versions cannot tell what is waiting in the construction queue,
# so the mod remembers its own orders per state and crosses them off when the building level rises.
MDAE_track:
    v.open := 0
    v.open_power := 0
    v.open_work := 0
    v.open_roads := 0
'''+('' if not P['docks'] else '    v.open_arms := 0\n    v.open_docks := 0\n')+'''    v.open_chips := 0
    t.finished := 0
    every_owned_state where {is_controlled_by = ROOT} & MDAE_open > 0:
'''
for c,b,cost,ex,sh,n in B:
    TRACK+=f'''        if v.p_{c} > 0:
            if bl.{b} > v.l_{c}:
                t.finished := 1
                v.p_{c} := max(v.p_{c} - bl.{b} + v.l_{c}, 0)
            v.l_{c} := bl.{b}
'''
TRACK+='''        # too long without any news: the orders were deleted
        if ROOT.MDAE_forget == 1:
'''+''.join(f'            v.p_{c} := 0\n' for c,*_ in B)+'''        v.shared := '''+' + '.join(f'v.p_{c}' for c,b,cost,ex,sh,n in B if sh)+'''
        v.open := v.shared + '''+' + '.join(f'v.p_{c}' for c,b,cost,ex,sh,n in B if not sh)+'''
        t.power := v.p_fos
        t.all := v.open
        t.roads := v.p_inf
        t.chips := v.p_chp
'''+('' if not P['docks'] else '        t.arms := v.p_arm\n        t.docks := v.p_doc\n')+'''        t.work := '''+' + '.join(f'v.p_{c}*ROOT.{WORK[c]}' for c,*_ in B if c in WORK)+'''
        ROOT:
            v.open += t.all
            v.open -= t.power
            v.open_power += t.power
            v.open_work += t.work
            v.open_roads += t.roads
            v.open_chips += t.chips
'''+('' if not P['docks'] else '            v.open_arms += t.arms\n            v.open_docks += t.docks\n')+'''    v.forget := 0
    if any(t.finished == 1 | v.open == 0 & v.open_power == 0):
        v.quiet := 0
    else:
        # thousands of construction points spent since the last building opened; the dearest one costs about 65
        v.quiet += min(t.civs, 15)*t.speed*§pq§
        if v.quiet > 150:
            v.forget := 1
            v.quiet := 0
'''
# Millennium Dawn's paid building projects: number, idea, buildings
PROJ=[(1,'industrial_projects_idea',('civ',)),(2,'service_constructions_idea',('off',)),(3,'agro_industrial_expansion_idea',('agr',)),(4,'advanced_manufacturing_idea',('chp','cmp','ref')),
(5,'infrastructure_investiture_idea',('inf','net','ral')),(6,'energy_grid_modernization_idea',('fos',)),(7,'arms_industry_stipends_idea',('arm',))]
if P['proj']:
    _k={c:cost for c,b,cost,*_ in B}
    def _r(s,a,b):
        assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
    TRACK=_r(TRACK,'    v.open_chips := 0\n    t.finished := 0\n','    v.open_chips := 0\n'+''.join(f'    v.q_{n} := 0\n' for n,*_ in PROJ)+'    t.finished := 0\n')
    TRACK=_r(TRACK,'        t.power := v.p_fos\n',''.join(f'        t.q_{n} := '+' + '.join(f'v.p_{c}*{_k[c]}' for c in L)+'\n' for n,i,L in PROJ)+'        t.power := v.p_fos\n')
    TRACK=_r(TRACK,'            v.open_chips += t.chips\n','            v.open_chips += t.chips\n'+''.join(f'            v.q_{n} += t.q_{n}\n' for n,*_ in PROJ))
PROJECT='''
# Millennium Dawn's paid building projects: one kind of building goes up 20% faster for 0.1% of the GDP per week.
# Switching is free, so the project follows what the mod is building at the moment
MDAE_project:
    # switched off or changed by hand: the player decides for the next half year
    if v.proj > 0 & !flag(active_economic_project):
        v.proj := 0
        '''+W('MDAE_proj_wait',180)+'''
    if !flag(MDAE_proj_wait) & any(v.proj > 0 | !flag(active_economic_project)):
        MDAE_read!
        t.lam0 := t.lamavg
        t.all := '''+' + '.join(f'v.q_{n}' for n,*_ in PROJ)+'''
        t.most := max('''+', '.join(f'v.q_{n}' for n,*_ in PROJ)+''')
        t.want := 0
        t.price := (mod.projects_cost_modifier + 1)*5.2
        t.base := t.soft
        if v.proj > 0:
            t.base += t.price
        t.x := t.base - t.price*0.5
        MDAE_money_worth!
        t.gain := t.most/max(t.all, 1)*t.bg/t.speed*0.2
        t.bar := t.price*t.lam*§prjm§
        # no going back and forth every week
        if v.proj > 0:
            t.bar *= 0.7
        t.left := t.base - t.price
        if t.most > 0 & t.gain > t.bar & t.left > §prjf§ & t.years > 1:
'''+''.join(f'''            {"if" if n==1 else "elif"} v.q_{n} == t.most:
                t.want := {n}
''' for n,*_ in PROJ)+'''        if t.want != v.proj:
            if v.proj > 0:
                clr_country_flag = active_economic_project
'''+''.join(f'''            if v.proj == {n}:
                remove_ideas = {i}
''' for n,i,_ in PROJ)+'''            v.proj := t.want
            if v.proj > 0:
                set_country_flag = active_economic_project
'''+''.join(f'''            if v.proj == {n}:
                add_ideas = {i}
''' for n,i,_ in PROJ)+'''            ingame_update_setup!
            '''+LOG('paid building project is now number [?MDAE_proj|0]')+'''
'''
# ------- one order
ORDER=''
for c,b,cost,ex,sh,n in B:
    nm=b.replace('_',' ')
    ORDER+=f'''
MDAE_order_{c}:
    var:mdt_st_{c}:
        add_building_construction = {{ type = {b} level = 1 instant_build = no }}
        if !hasvar(MDAE_p_{c}):
            v.p_{c} := 0
        if v.p_{c} == 0:
            v.l_{c} := bl.{b}
        v.p_{c} += 1
        v.open += 1
        {"v.shared += 1" if sh else ""}
        log = "[GetDateText]: AUTO ECONOMY [ROOT.GetTag]: queued {nm} in [THIS.GetName]"
    {"v.open_power += 1" if c=="fos" else "v.open += 1"}
    {"v.open_roads += 1" if c=="inf" else "v.open_chips += 1" if c=="chp" else "v.open_arms += 1" if c=="arm" and P['docks'] else "v.open_docks += 1" if c=="doc" else ""}
    {f"v.open_work += {WORK[c]}" if c in WORK else ""}
    v.orders += 1
    v.last_building := {n}
    t.done := 1
'''
# ------- values of the building types and the scan over the states
def val(base,mod,pf,plus=0):return f'(mod.{mod}*{pf} + {base+plus})*t.pr'
PREP='''
# GDP one building adds, in billions, and which types still find workers
MDAE_values:
    MDAE_read!
    t.v_civ := '''+val(17.5,'civilian_factories_productivity',20)+'''
    t.v_off := '''+val(50,'offices_productivity',50)+'''
    t.v_agr := '''+val(25,'agricolture_productivity_modifier',25)+'''
    t.v_chp := '''+val(32,'microchip_plant_productivity_modifier',35,4)+'''
    t.v_cmp := '''+val(28,'composite_plant_productivity_modifier',30,4)+'''
    t.v_ref := '''+val(10,'synthetic_refinery_productivity_modifier',10)+'''
    # thousands of people without a job, minus the ones waiting for a building to open
    t.idle := total_unemployed*1000 - v.open_work
    t.keep_w := workforce_total_display*10
    t.w := t.idle - t.keep_w
'''+('''    # civilian factories build without workers too, so theirs can move to better places when nobody else is left (see MDAE_try_staff)
    t.spare := 0
    t.w_civ := t.v_civ/max(workers_per_civ_fac_display, 1)
    if hasvar(civilian_factory_employment_var) & !hasvar(treasury_rate_with_interest) & !flag(MDAE_up_staff):
        t.spare := industrial_complex_total*workers_per_civ_fac_display*civilian_factory_employment_var*0.8
'''+('''    elif hasvar(office_priority):
        t.spare := workers_in_civ_facs*800
''' if P['labor'] else '')+'''    t.idles := t.idle + t.spare
    t.ws := t.w + t.spare
''' if P['staff'] and P['swork'] else '')+'''    t.a_civ := 0
    if t.w > workers_per_civ_fac_display:
        t.a_civ := 1
    t.a_off := 0
    if t.w > workers_per_office_display:
        t.a_off := 1
    t.a_agr := 0
    if t.w > workers_per_agriculture_district_display:
        t.a_agr := 1
'''+('''    elif t.ws > workers_per_agriculture_district_display:
        t.a_agr := 1
        t.v_agr -= workers_per_agriculture_district_display*t.w_civ
''' if P['staff'] and P['swork'] else '')+'''    t.a_ref := 0
    if t.w > workers_per_synthetic_refinery_display:
        t.a_ref := 1
    # chip and composite plants may use the whole reserve: they bring the most per worker
    t.a_chp := 0
    if t.idle > workers_per_microchip_plant_display:
        t.a_chp := 1
'''+('''    elif t.idles > workers_per_microchip_plant_display:
        t.a_chp := 1
        t.v_chp -= workers_per_microchip_plant_display*t.w_civ
''' if P['staff'] and P['swork'] else '')+'''    t.a_cmp := 0
    if t.idle > workers_per_composite_plant_display:
        t.a_cmp := 1
'''+('''    elif t.idles > workers_per_composite_plant_display:
        t.a_cmp := 1
        t.v_cmp -= workers_per_composite_plant_display*t.w_civ
''' if P['staff'] and P['swork'] else '')+'''    # how much a new civilian factory still builds before the plan ends or the work runs out
'''+('''    # the longer the plan, the more years count: after ten years a short view wins, after twenty a long one
    t.hz := clamp(t.years*§civa§ + §civb§, 0, v.civ_years)
    t.t := clamp(t.years - 1, 0, t.hz)
''' if P['civa'] else '''    t.t := clamp(t.years - 1, 0, v.civ_years)
''')+'''    t.output := t.civs*t.speed*§py§
    t.sat := clamp(1 - t.output*t.t/max(v.work_left, 1)*§satk§, 0, 1)
    t.civ_total := (1 - t.cg)*t.speed*§py§*t.t*v.worth*t.sat + t.v_civ
    # people want microchips: every plant adds about 1.5% stability until the demand is covered (at most +15%)
    t.chips := country_base_microchip_civ_consumption_stab_var + v.open_chips*0.015
    if t.chips < 0.14:
        t.v_chp += t.sig*t.gdp*0.015/t.one*§chips§
    # what faster roads save: points that will be spent in one good state
    t.road := t.output*min(t.t, 5)*0.35
    t.gscale := t.gdp*t.grow/100*t.h*0.5
    t.worth := v.worth
    t.lastsp := max(v.best_speed, 1)
    t.roads := v.open_roads
    t.topsp := 1
'''
for _l,_n in(('t.v_civ := ','kciv'),('t.v_off := ','koff'),('t.v_agr := ','kagr'),('t.v_chp := ','kchp'),('t.v_cmp := ','kcmp'),('t.civ_total := ','kciv')):PREP=knob(PREP,_l,_n)
# when nobody is without a job, offices and farms can also give workers away (their buttons: see MDAE_try_staff)
if P['labor']:
    def _one(x,y):
        global PREP
        assert PREP.count(x)==1,(PREP.count(x),x);PREP=PREP.replace(x,y)
    # what a civilian factory still builds is part of what its workers are worth: work that out first
    _i=PREP.index('    # how much a new civilian factory still builds before the plan ends');_j=PREP.index('    # people want microchips: every plant');_blk=PREP[_i:_j]
    PREP=PREP[:_i]+PREP[_j:];_one('    # thousands of people without a job, minus the ones waiting for a building to open\n',_blk+'    # thousands of people without a job, minus the ones waiting for a building to open\n')
    _sb=P['stafp'] if P['stafb']<0 else P['stafb']
    if P['stafp'] or _sb:_one("    t.w_civ := t.v_civ/max(workers_per_civ_fac_display, 1)\n","    t.w_civ := ((t.civ_total - t.v_civ)*"+f'{_sb:g}'+" + t.v_civ)/max(workers_per_civ_fac_display, 1)\n    # the same for a million workers, without what the factory itself brings and without productivity\n    t.w_build := (t.civ_total - t.v_civ)*§stafp§*1000/max(workers_per_civ_fac_display, 1)/t.pr\n")
    _one("""    t.ws := t.w + t.spare
""","""    t.ws := t.w + t.spare
    # what a thousand workers bring in the offices and on the farms, and how many could leave
    t.r_off := t.v_off/max(workers_per_office_display, 1)
    t.r_agr := t.v_agr/max(workers_per_agriculture_district_display, 1)
    t.s_off := 0
    t.s_agr := 0
    if hasvar(office_priority):
        # Millennium Dawn 2.1: priorities instead of buttons
        t.s_off := workers_in_offices*1000*§labs§
        t.s_agr := workers_in_agriculture_district*1000*§labs§
    elif hasvar(civilian_factory_employment_var) & !hasvar(treasury_rate_with_interest):
        if !flag(MDAE_up_off):
            t.s_off := office_park_total*workers_per_office_display*office_employment_var*§labs§
        if !flag(MDAE_up_agr):
            t.s_agr := agriculture_district_total*workers_per_agriculture_district_display*agriculture_district_employment_var*§labs§
    # first the ones who bring the least
    t.r_lo := t.r_off
    t.i_lo := t.idles + t.s_off
    t.r_hi := t.r_agr
    if t.r_agr < t.r_off:
        t.r_lo := t.r_agr
        t.i_lo := t.idles + t.s_agr
        t.r_hi := t.r_off
    t.i_hi := t.idles + t.s_off + t.s_agr
    t.x_off := t.ws + t.s_agr
    t.x_agr := t.ws + t.s_off
    t.f_off := t.r_off*§labf§
    t.f_agr := t.r_agr*§labf§
""")
    for _n,_v in(('microchip_plant','chp'),('composite_plant','cmp')):
        _q=f"        t.v_{_v} -= workers_per_{_n}_display*t.w_civ\n"
        _one(_q,_q+f"""    elif t.i_lo > workers_per_{_n}_display:
        t.a_{_v} := 1
        t.v_{_v} -= workers_per_{_n}_display*t.r_lo
    elif t.i_hi > workers_per_{_n}_display:
        t.a_{_v} := 1
        t.v_{_v} -= workers_per_{_n}_display*t.r_hi
""")
    _q="        t.v_agr -= workers_per_agriculture_district_display*t.w_civ\n"
    _one(_q,_q+"""    elif t.x_agr > workers_per_agriculture_district_display & t.r_off < t.f_agr:
        t.a_agr := 1
        t.v_agr -= workers_per_agriculture_district_display*t.r_off
""")
    if P['labo']:
        _q="    if t.w > workers_per_office_display:\n        t.a_off := 1\n"
        _one(_q,_q+"""    elif t.ws > workers_per_office_display & t.w_civ < t.f_off:
        t.a_off := 1
        t.v_off -= workers_per_office_display*t.w_civ
    elif t.x_off > workers_per_office_display & t.r_agr < t.f_off:
        t.a_off := 1
        t.v_off -= workers_per_office_display*t.r_agr
""")
# growth first: own weights for the building types
if P['dual']:
    _g=''.join(f'        t.{v} *= {P[k]}\n' for v,k in(('v_civ','g_kciv'),('civ_total','g_kciv'),('v_off','g_koff'),('v_agr','g_kagr'),('v_chp','g_kchp'),('v_cmp','g_kcmp')) if P[k]!=1)
    if _g:
        _a='    t.roads := v.open_roads\n';assert PREP.count(_a)==1
        PREP=PREP.replace(_a,'    if t.grw == 1:\n'+_g+_a)
# a worker who leaves a civilian factory also takes building speed away
if P['stafp'] and P['staff'] and P['swork'] and not P['labor']:
    _a="    t.w_civ := t.v_civ/max(workers_per_civ_fac_display, 1)\n";assert PREP.count(_a)==1
    PREP=PREP.replace(_a,'')
    _x='''        t.v_agr -= workers_per_agriculture_district_display*t.w_civ
''';_b=[('agriculture_district','agr'),('microchip_plant','chp'),('composite_plant','cmp')]
    for _n,_v in _b:
        _q=f"        t.v_{_v} -= workers_per_{_n}_display*t.w_civ\n";assert PREP.count(_q)==1;PREP=PREP.replace(_q,f"        t.m_{_v} := 1\n")
        _q=f"    t.a_{_v} := 0\n";assert PREP.count(_q)==1;PREP=PREP.replace(_q,_q+f"    t.m_{_v} := 0\n")
    _i=PREP.index('    t.civ_total := ');_j=PREP.index('\n',_i)+1
    PREP=PREP[:_j]+'''    # what a worker brings in a civilian factory: its own GDP and what it builds
    t.w_civ := ((t.civ_total - t.v_civ)*§stafp§ + t.v_civ)/max(workers_per_civ_fac_display, 1)
'''+''.join(f'''    if t.m_{v} == 1:
        t.v_{v} -= workers_per_{n}_display*t.w_civ
''' for n,v in _b)+PREP[_j:]
# the same for the first four years only
for _l,_n in(('t.civ_total := ','kciv_e'),('t.v_off := ','koff_e'),('t.v_agr := ','kagr_e')):
    if P[_n]!=1:
        _i=PREP.index('    '+_l);_j=PREP.index('\n',_i)+1;_v=_l.split(' :=')[0]
        if _n=='kciv_e' and P['kciv']!=1:_j=PREP.index('\n',_j)+1
        PREP=PREP[:_j]+f"    if g.year < 2004:\n        {_v} *= {P[_n]}\n"+PREP[_j:]
if P['kkeep']!=1:PREP=PREP.replace('t.keep_w := workforce_total_display*10',f"t.keep_w := workforce_total_display*{10*P['kkeep']:.4g}")
def best(c,score,ind,cond=None):
    s=''
    if P.get('k'+c,1)!=1 and c in('net','ral'):score=f"({score})*{P['k'+c]}"
    if cond:s+=f'{ind}if {cond}:\n';ind+='    '
    return s+f'''{ind}t.s := {score}
{ind}if t.s > t.b_{c}:
{ind}    t.b_{c} := t.s
{ind}    t.st_{c} := THIS.id
'''
SCAN='''
# Looks at every state once and keeps the best place for each type (GDP per 1000 construction points)
MDAE_scan:
'''+''.join(f'    t.b_{c} := 0\n' for c,*_ in B)+'''    every_owned_state where {is_controlled_by = ROOT}:
        if !hasvar(MDAE_open):
'''+''.join(f'            v.p_{c} := 0\n' for c,*_ in B)+'''            v.open := 0
            v.shared := 0
            v.free := 0
        t.sp := bl.infrastructure*0.125 + 1
        # small bonus for states with room, so work stays concentrated behind good roads
        t.sq := v.free*0.002 + t.sp
        t.room := 0
        if '''+fits('offices','v.shared',10)+''':
            t.room := 1
        # a state holds at most 50 civilian factories, however many slots it has
        t.full := bl.industrial_complex + v.p_civ
        if t.room == 1:
'''+best('civ','t.sq*t.civ_total/33.15','            ','t.a_civ == 1 & t.full < 50')\
+best('off','t.sq*t.v_off/40','            ','t.a_off == 1')\
+best('agr','t.sq*t.v_agr/(15 + (bl.agriculture_district + v.p_agr)*1.25)','            ','t.a_agr == 1 & '+fits('agriculture_district','v.p_agr',5))\
+best('chp','t.sq*t.v_chp/(45 + (bl.microchip_plant + v.p_chp)*4)','            ','t.a_chp == 1 & '+fits('microchip_plant','v.p_chp',5))\
+best('cmp','t.sq*t.v_cmp/(45 + (bl.composite_plant + v.p_cmp)*4)','            ','t.a_cmp == 1 & '+fits('composite_plant','v.p_cmp',5))\
+best('ref','t.sq*t.v_ref/32','            ','t.a_ref == 1 & '+fits('synthetic_refinery','v.p_ref',2))\
+best('arm','t.sq','            ','t.want_arms == 1 & '+fits('arms_factory','v.p_arm',5))+(best('doc','t.sq','            ','t.want_docks == 1 & {is_coastal = yes} & '+fits('dockyard','v.p_doc',3)) if P['docks'] else '')+'''        # share of the people living here, for growth effects of roads, rails and internet
        t.shr := state_population_k/max(ROOT.population_total_m, 0.01)/1000
'''+best('net','(t.shr*t.gscale*0.05 + t.pr*3.5)*t.sp/(5 + (bl.internet_station + v.p_net)*1.45)','        ',fits('internet_station','v.p_net',2))\
+best('ral','(t.shr*t.gscale*0.025 + t.pr*2.5 + t.v_chp*0.15*t.fewslots)*t.sp/(4 + (bl.rail_terminal + v.p_ral)*2.5)','        ',fits('rail_terminal','v.p_ral',2))\
+'''        t.left := v.free - v.shared
        if t.room == 1 & t.sp > t.topsp:
            t.topsp := t.sp
        # a road pays when this state becomes the best place to build in; one road at a time
        if t.left > 3 & t.roads == 0 & {free_building_slots = { building = infrastructure size > 0 include_locked = no }}:
            t.pts := min(t.left*37, t.road)
            t.after := t.sp + 0.125
            t.s := (1 - t.lastsp/t.after)*t.pts*§infra_w§*t.worth/(10 + bl.infrastructure*4.5)
            if t.s > t.b_inf:
                t.b_inf := t.s
                t.st_inf := THIS.id
'''
BUILD='''
# GDP per 1000 points of the best normal building (ref) and of the best building of all (top)
MDAE_look:
    MDAE_values!
    MDAE_scan!
    v.best_speed := t.topsp
    t.ref := max(t.b_off, t.b_agr, t.b_chp, t.b_cmp, t.b_ref, t.b_net, t.b_ral)
    t.top := max(t.ref, t.b_civ, t.b_inf)

MDAE_build:
    MDAE_track!
    MDAE_values!
    # share of civilian factories that really build; about 15 of them work on one project
    t.goal := t.civs/§gdiv§ + §gpar§
    v.open_goal := round(clamp(t.goal, 2, 30))
    MDAE_power!
    v.civs_free := t.civs
    # the panel advises a civilian research facility for special projects (chips, composites, maglev trains, water). It costs as much as 1.4 civilian factories
    # and brings about 11% more GDP after 15 years, so only when enough factories build and the plan is long enough
    t.x := 10
    if t.years > 15:
        t.x := 7
    v.lab_ok := 0
    if t.civs >= t.x & t.years > 9:
        v.lab_ok := 1
    t.fewslots := 0
    if v.free < 12:
        t.fewslots := 1
    t.loops := 0
    t.stop := 0
    while v.open < v.open_goal & t.loops < 6 & t.stop == 0:
        t.loops += 1
        v.turn += 1
        t.half := mod_(v.turn, 2)
        t.want_arms := 0
'''+('        t.want_docks := 0\n' if P['docks'] else '')+'''        if t.half == 1:
            # a small far-off war can last for years and must not take half of all construction
            if any(MDAE_mode == 2 | MDAE_mode == 0 & {has_war = yes} & any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1})):
                t.want_arms := 1
'''+('' if not P['armd'] else '''            # in peace weapons wait while the country spends far more than it earns: idle arms factories cost money every week
            if MDAE_mode == 2 & {has_war = no} & any(t.soft < -§armd§ | t.brake > §armb§):
                t.want_arms := 0
''')+''''''+('' if not P['docks'] else '''        # a country with a navy gets one dockyard for every four arms factories; the player can pause that or order it for a small navy
        if t.want_arms == 1 & MDAE_mode == 2 & !flag(MDAE_no_docks) & any(num_of_naval_factories > 2 | flag(MDAE_docks)):
            t.x := (num_of_military_factories + v.open_arms)*§dockr§
            t.y := num_of_naval_factories + v.open_docks
            if t.y < t.x:
                t.want_docks := 1
''')+'''        MDAE_look!
        if t.ref > 0:
            v.worth := t.ref*0.3 + v.worth*0.7
        else:
            v.worth *= 0.9
        v.worth_now := t.top*0.3 + v.worth_now*0.7
        # a slow building pays late and holds up everything behind it: with few factories the quick ones come first,
        # but never before a new civilian factory that is worth more, because factories build more factories
        t.slow := §disc§/max(min(t.civs, 15)*t.speed*§py§, 1)
        t.x := t.slow*40
        t.b_off := t.b_off/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*17
        t.b_agr := t.b_agr/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*50
        t.b_chp := t.b_chp/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*50
        t.b_cmp := t.b_cmp/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*32
        t.b_ref := t.b_ref/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*7
        t.b_net := t.b_net/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*6.5
        t.b_ral := t.b_ral/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.x := t.slow*12
        t.b_inf := t.b_inf/(t.x*t.x*0.167 + t.x*0.5 + 1)
        t.pick := max(t.b_off, t.b_agr, t.b_chp, t.b_cmp, t.b_ref, t.b_net, t.b_ral, t.b_inf)
        t.done := 0
'''+('        if t.want_arms == 1 & t.b_arm > 0:\n' if not P['docks'] else '''        if t.want_docks == 1 & t.b_doc > 0:
            MDAE_order_doc!
        elif t.want_arms == 1 & t.b_arm > 0:
''')+'''            MDAE_order_arm!
        else:
            if t.top > 0:
                if t.b_civ == t.top:
                    MDAE_order_civ!
                elif t.pick == 0:
                    t.done := 0
                elif t.b_inf == t.pick:
                    MDAE_order_inf!
                elif t.b_off == t.pick:
                    MDAE_order_off!
                elif t.b_agr == t.pick:
                    MDAE_order_agr!
                elif t.b_chp == t.pick:
                    MDAE_order_chp!
                elif t.b_cmp == t.pick:
                    MDAE_order_cmp!
                elif t.b_ref == t.pick:
                    MDAE_order_ref!
                elif t.b_net == t.pick:
                    MDAE_order_net!
                elif t.b_ral == t.pick:
                    MDAE_order_ral!
        if t.done == 0:
            t.stop := 1
    # nothing ordered for two months: find out again what construction is worth
    if t.loops > 0:
        v.stale := 0
    else:
        v.stale += 1
        if v.stale > 8 & t.civs < 1:
            v.stale := 0
            t.want_arms := 0
            MDAE_look!
            v.worth := t.ref*0.5 + v.worth*0.5
            v.worth_now := t.top*0.5 + v.worth_now*0.5

# Keeps power ahead of demand. Fossil plants are by far the cheapest power in the mod.
MDAE_power:
    v.peak := max(v.peak*0.996, energy_consumption)
    t.unit := max(fossil_pp_energy_per_plant_display, 0.5)
    t.supply := energy_difference_variable + energy_consumption + free_fossil_powerplants_power - v.reactor_lost
    t.lack := v.peak*1.04 + v.power_growth - t.supply - v.open_power*t.unit
    # without fuel the plants stand still, and more of them would not help
    if fuel_k < 1:
        t.lack := 0
    t.loops := 0
    t.done := 1
    while t.lack > 0 & t.loops < 4 & t.done == 1:
        t.loops += 1
        t.done := 0
        t.b_fos := 0
        every_owned_state where {is_controlled_by = ROOT} & '''+fits('fossil_powerplant','v.p_fos',4)+''':
            t.s := bl.infrastructure*0.125 + 1 - v.p_fos*0.3
            if t.s > t.b_fos:
                t.b_fos := t.s
                t.st_fos := THIS.id
        if t.b_fos > 0:
            MDAE_order_fos!
        t.lack -= t.unit
'''+('''    # four more fuel tanks at a time
    if t.small == 1 & !flag(MDAE_silo_wait):
        '''+W('MDAE_silo_wait',60)+'''
        t.loops := 0
        t.done := 1
        while t.loops < 4 & t.done == 1:
            t.loops += 1
            t.done := 0
            t.b_sil := 0
            every_owned_state where {is_controlled_by = ROOT} & '''+fits('fuel_silo','v.p_sil',4)+''':
                t.s := bl.infrastructure*0.125 + 1 - v.p_sil*0.3
                if t.s > t.b_sil:
                    t.b_sil := t.s
                    t.st_sil := THIS.id
            if t.b_sil > 0:
                MDAE_order_sil!
''' if P.get('silo') else '')+''''''
if P['armlook']:
    # high inflation can stop all weapon production: then military factories wait until they will soon work again
    _a='any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1})):\n                t.want_arms := 1\n';assert BUILD.count(_a)==1
    BUILD=BUILD.replace(_a,_a.replace('                t.want_arms := 1\n','                if mod.industrial_capacity_factory > §armlook§:\n                    t.want_arms := 1\n'))
if P['epol']:
    # demand of the coldest and hottest months under the normal energy policy: the season and the extra use, which Millennium Dawn's automation switches on when there is power to spare, are no reason to build plants
    BUILD=BUILD.replace('    v.peak := max(v.peak*0.996, energy_consumption)\n','    MDAE_power_need!\n    v.peak := t.use\n')+'''
MDAE_power_need:
    t.sea := energy_seasonal_population_demand_factor + 1
    t.use := population_energy_use_display_var/t.sea
    t.use := t.use*1.2 + energy_consumption - population_energy_use_display_var
    t.pol := 0
    if {has_idea = heavy_additional_consumption_spirit}:
        t.pol := 0.2
    elif {has_idea = some_additional_consumption_spirit}:
        t.pol := 0.1
    elif {has_idea = some_power_restrictions_spirit}:
        t.pol := -0.1
    elif {has_idea = heavy_power_restrictions_spirit}:
        t.pol := -0.2
    t.m := max(mod.energy_use_multiplier + 1, 0.1)
    t.use *= (t.m - t.pol)/t.m
'''
if P['kopen']!=1:BUILD=BUILD.replace('t.goal := t.civs/15 + 2.5',f"t.goal := t.civs/{15/P['kopen']:.4g} + 2.5")
if P['kpow']!=1:BUILD=BUILD.replace('t.lack := v.peak*1.04',f"t.lack := v.peak*{P['kpow']}")
MONTH='''
# Once a month: how much room is left, and how fast power demand grows
MDAE_count_room:
    v.free := 0
    t.plants := 0
    every_owned_state where {is_controlled_by = ROOT}:
        t.f := 0
'''+''.join(f'''        if {{free_building_slots = {{ building = offices size > {n} include_locked = no }}}}:
            t.f := {n+1}
''' for n in range(30))+'''        v.free := t.f
        t.cap := max(10 - bl.microchip_plant - bl.composite_plant, 0)
        t.plants += min(t.cap, t.f)
        ROOT:
            v.free += t.f
    # work left: buildings that need many workers, as many as there are people for, then chip and composite plants
    t.many := min(v.free, max(total_unemployed*§satj§, 0))
    t.few := min(max(v.free - t.many, 0), t.plants)
    v.work_left := t.many*36 + t.few*55 + 100
    v.power_growth := clamp((energy_consumption - v.power_last)*5, 0, energy_consumption*0.12)
    v.power_last := energy_consumption
'''
if P['epol']:
    a='''    v.power_growth := clamp((energy_consumption - v.power_last)*5, 0, energy_consumption*0.12)
    v.power_last := energy_consumption
''';assert MONTH.count(a)==1
    MONTH=MONTH.replace(a,'''    MDAE_power_need!
    v.power_growth := clamp((t.use - v.power_last)*§plead§, 0, t.use*0.12)
    v.power_last := t.use
''')
# test only: own civilian factories first, up to a number and a year
if P.get('cfirst'):
    a='        t.full := bl.industrial_complex + v.p_civ\n';assert SCAN.count(a)==1
    SCAN=SCAN.replace(a,a+'        t.nciv += t.full\n').replace('MDAE_scan:\n','MDAE_scan:\n    t.nciv := 0\n',1)
    a='    t.top := max(t.ref, t.b_civ, t.b_inf)\n';assert BUILD.count(a)==1,BUILD.count(a)
    BUILD=BUILD.replace(a,'    if t.nciv < §cfirst§ & t.b_civ > 0 & g.year < §cuntil§:\n        t.b_civ := 99\n'+a)
if P.get('cforce'):
    a='    if t.w > workers_per_civ_fac_display:\n';assert PREP.count(a)==1
    PREP=PREP.replace(a,'    if t.w > -9999:\n')
if __name__=='__main__':
    for n in('TRACK','ORDER','PREP','SCAN','BUILD','MONTH'):print(n,len(build(globals()[n]).split('\n')))
    print(build(SCAN)[:3000])
