"""Part C: the builder and the monthly count"""
from gen10b import *
# code, building, cost (thousands), extra per level, uses a shared slot, number for the panel, name for the log
B=[('civ','industrial_complex',33.15,0,1,1),('off','offices',40,0,1,2),('agr','agriculture_district',15,1.25,1,3),('chp','microchip_plant',45,4,1,4),
('cmp','composite_plant',45,4,1,5),('ref','synthetic_refinery',32,0,1,6),('arm','arms_factory',42,0,1,7),('net','internet_station',5,1.45,0,8),('ral','rail_terminal',4,2.5,0,9),('inf','infrastructure',10,4.5,0,10),('fos','fossil_powerplant',9.5,0,0,11),('sil','fuel_silo',4,0,0,12)]
WORK={'civ':'workers_per_civ_fac_display','off':'workers_per_office_display','agr':'workers_per_agriculture_district_display','chp':'workers_per_microchip_plant_display','cmp':'workers_per_composite_plant_display','ref':'workers_per_synthetic_refinery_display','arm':'workers_per_mil_fac_display'}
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
    v.open_chips := 0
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
        t.work := v.p_civ*ROOT.workers_per_civ_fac_display + v.p_off*ROOT.workers_per_office_display + v.p_agr*ROOT.workers_per_agriculture_district_display + v.p_ref*ROOT.workers_per_synthetic_refinery_display + v.p_chp*ROOT.workers_per_microchip_plant_display + v.p_cmp*ROOT.workers_per_composite_plant_display + v.p_arm*ROOT.workers_per_mil_fac_display
        ROOT:
            v.open += t.all
            v.open -= t.power
            v.open_power += t.power
            v.open_work += t.work
            v.open_roads += t.roads
            v.open_chips += t.chips
    v.forget := 0
    if any(t.finished == 1 | v.open == 0 & v.open_power == 0):
        v.quiet := 0
    else:
        # thousands of construction points spent since the last building opened; the dearest one costs about 65
        v.quiet += min(t.civs, 15)*t.speed*§pq§
        if v.quiet > 150:
            v.forget := 1
            v.quiet := 0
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
    {"v.open_roads += 1" if c=="inf" else "v.open_chips += 1" if c=="chp" else ""}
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
    t.idles := t.idle + t.spare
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
    t.t := clamp(t.years - 1, 0, v.civ_years)
    t.output := t.civs*t.speed*§py§
    t.sat := clamp(1 - t.output*t.t/max(v.work_left, 1)*0.8, 0, 1)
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
def best(c,score,ind,cond=None):
    s=''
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
+best('arm','t.sq','            ','t.want_arms == 1 & '+fits('arms_factory','v.p_arm',5))+'''        # share of the people living here, for growth effects of roads, rails and internet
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
    t.goal := t.civs/15 + 2.5
    v.open_goal := round(clamp(t.goal, 2, 30))
    MDAE_power!
    v.civs_free := t.civs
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
        if t.half == 1:
            # a small far-off war can last for years and must not take half of all construction
            if any(MDAE_mode == 2 | MDAE_mode == 0 & {has_war = yes} & any({enemies_strength_ratio > 0.5} | {surrender_progress > 0.1})):
                t.want_arms := 1
        MDAE_look!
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
        if t.want_arms == 1 & t.b_arm > 0:
            MDAE_order_arm!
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
    t.many := min(v.free, max(total_unemployed*4, 0))
    t.few := min(max(v.free - t.many, 0), t.plants)
    v.work_left := t.many*36 + t.few*55 + 100
    v.power_growth := clamp((energy_consumption - v.power_last)*5, 0, energy_consumption*0.12)
    v.power_last := energy_consumption
'''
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
