"""focsafe.py : which national focuses the advice must never name, because they start wars, move land, change the government, the alliances or the army. safe(i, X) for one focus"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import re,json,os
import focusx
SP=HERE
HARD=set(focusx.POLIT)|set('''release release_puppet release_autonomy NATO_join NATO_join_via_event CSTO_leave CSTO_join BRICS_join_via_event dismantle_faction delete_unit delete_units delete_unit_template_and_units disband
transfer_units_fraction remove_state_core remove_core_of load_focus_tree ban_all_parties_except_array set_partyall_banned ban_party_scripted_call damage_building damage_province increase_conscription_effect give_resource_rights add_to_war
start_border_war create_dynamic_country kill_country_leader retire_country_leader launch_nuke set_capital change_tag_from send_embargo become_exiled_in form_government transfer_navy transfer_ship destroy_ships destroy_ship set_nationality
remove_unit_leader kill_operative end_wars force_government ITA_queue_roman_wargoal_target ITA_grant_roman_wargoals enable_elections_with_no_leader_change disable_elections_with_no_leader_change UKR_setup_revolt_government SIA_coup_set_risk
set_state_controller set_state_controller_to set_state_owner set_state_owner_to goto_state_controller add_autonomy_ratio give_military_access give_guarantee set_volunteer_army_effect leave_nato leave_eu EU_leave subject_ideology'''.split())
# religion, rights and repression: politics, so the advice leaves them to the player (looked for in the code name and in the English name)
RX=re.compile(r"""wom[ae]n|gender|mutaw|lgbt|homosex|same.sex|(?<![a-z])gay|ethnic|cleansing|genocid|holocaust|expel|expuls|deport|purge|persecut|sharia|islam|muslim|christian|church|orthodox|catholic|protestant|buddh|hindu|jewish|judai|zionis|jihad|relig|(?<![a-z])faith|clergy|mosque|ulema|ayatol|fatwa|minorit|censor|repress|crack.?down
|martial.law|dictator|fascis|(?<![a-z])nazi|communis|marxis|leninis|stalinis|(?<![a-z])mao(?![a-z])|juche|supremac|racis[mt]|slavery|segregat|apartheid|eugenic|sterili[sz]|concentration.camp|gulag|execution|assassin|torture|arrest|secret.police|one.party|single.party|monarch|throne|(?<![a-z])ban(ning|s)?(?![a-z])|outlaw|caliph|emirate
|totalitar|authoritar|junta|(?<![a-z])coup(?![a-z])|abortion|contracept|patriarch|opposition|dissident|(?<![a-z])jail|prison|death.penalty|propagand|(?<![a-z])cult(?![a-z])|separatis|insurgen|rebels?(?![a-z])|martyr|holy.war|terror
|(?<![a-z])copt(s|ic)?(?![a-z])|sunni|(?<![a-z])shi.?a(?![a-z])|shi.?ite|alawi|(?<![a-z])imam|quran|koran|(?<![a-z])bible|hijab|veil(?![a-z])|headscar|(?<![a-z])pope(?![a-z])|papacy|holy.see|monaster|yeshiva|madras(a|ah|ati)(?![a-z])|(?<![a-z])hajj|pilgrim|cleric|(?<![a-z])gods?(?![a-z])|sikh|(?<![a-z])temple|sacred|theolog
|kurd|tuareg|hazara|sahrawi|rohing|berber|amazigh|tatari[sz]|bashkiri[sz]|indigenous.(people|land|lang|cult|milit|ngo)|native.(people|protest|question)|gypsies|racial|(german|tai|aryan).race|caste
|suppress(?!ion.of.enemy)|(?<![a-z])crush(?!ing.mafia)|oppress|silenc|detain|surveil|cctv|clamp.?down|punish(?!.corrupt)|traitor|enem(y|ies).of.the|foreign.agent|(?<![a-z])ngo.?s?(?![a-z])|(free|freedom).*press(?![a-z])|press.freedom|(control|attack|close|under.control|restrict).*media|medias?.under|the.(medias|journalists)|curfew|critics|dissent|activism|feminis|marriage|(?<![a-z])hate(?![a-z])
|traditional.(values|family)|family.(values|protection)|extremis|informant|(?<![a-z])spy(ing)?.on|restrictions.on|purif|homophob|chastity|genital|polygam|blasphem|apostas""".replace('\n',''),re.I)
# nationalism, autocracy, militarism and claims on others: left out as well, unless the name is clearly about the economy (RE)
WIDE=1   # 0 = only wars, land, government, religion, rights and repression; 1 = this too; 2 = no party politics at all either
RY=re.compile(r"""autocra|autarch|loyal|annex|reunif|re-unif|(?<![a-z])nationalis[mt]|militari[sz]|militarism|police.state|immigra|migrant|refugee|territorial.demand|(?<![a-z])king(?![a-z])|kingdom|emperor|imperial|empire|(?<![a-z])soviet|(?<![a-z])tsar|irredent
|greater.(?!econom|prod|effic|invest)|reclaim|colon[iy]|independence|secession|autonom|oligarch|mercenar|wagner|invade|invasion|conquer|conquest|(?<![a-z])regime""".replace('\n',''),re.I)
# party politics: allowed, because in many trees they open the economy branch, but the panel says that this is a political choice too
RP=re.compile(r"""ideolog|conservatism|radical|tribal|tribes|language|citizenship|national.(pride|identity|awaken)|sprawiedliwo|succession|successor|socialis|democra|liberalism|liberals|(?<![a-z])liberal(?![a-z])|conservativ|populis|(?<![a-z])party(?![a-z])|parties|election|coalition|referend|president(?!ial.regiment)|parliament|constitution(?!al.welfare)|(?<![a-z])(left|right|centre|center).wing|govern(ment|ing)|politic|opposition|cabinet""".replace('\n',''),re.I)
RE=re.compile(r"econom|(?<![a-z])(energy|oil|gas|ports?|trade|trading|tax|taxes|chips?|grain|minerals?|budget|wealth|financ\w*|bank\w*|industr\w*|tech|technolog\w*|agricultur\w*|farm\w*|factor\w*|invest\w*|welfare|pensions?|pensioners|university|scien\w*|visa\W?free|business\w*|market reforms?|infrastructure)(?![a-z])",re.I)   # these are about the economy after all
# read one by one: harmless in spite of one word of the name ("United Kingdom Space Command", "Packaging Empire", "Expel Corrupt Officials" ...)
OK=set("""CUB_revolutionary_army NKO_revolutionary_military_spirit JAP_renewable_energy_expansion JAP_hybrid_powertrains ENG_foster_the_tech_revolution GCC_asymmetric_warfare LBA_military_commission_to_truck_and_bus_company
SIA_education_for_the_future SIA_rearmament ENG_united_kingdom_space_command SIA_national_grid JAP_motorcycle_kingdom SIA_two_oceans_one_kingdom SIA_digital_kingdom SIA_escape_the_trap USA_focus_2004_economic_crackdowns
CHI_ditiao_gang_crackdown PER_control_tax_evasion CHI_three_red_lines_crackdown BRA_crackdown_on_corruption IND_crackdown_counterfeit ARM_crackdown_on_corruption TUR_crack_down_corruption BRA_crush_corruption VEN_purge_out_corruption
NKR_economy_corruption CHI_HKG_greater_bay_area USA_focus_greater_lakes_region USA_focus_great_plains_states_region USA_focus_greater_plains_act GRN_focus_Greater_West_Highway_Project CAN_greater_military_cooperation
COM_greater_inter_island_cooperation GEO_soviet_airbase CUB_restore_sovie_sub RAJ_revit_soviet_ships BOT_assert_independence SWI_defending_swiss_independence SWI_domestic_independence SAU_king_abdulaziz_royal_guard
SAU_king_fahd_medical_city SAU_the_king_abdullah_scholarship_program SAU_madrasati_and_curriculum_reform SAU_jeddah_islamic_port_expansion HOL_markermeer_reclamation ROM_unit_autonomy AST_autonomous_ops SWE_ban_fossil_subsidies
POL_ban_foreign_takeovers JAP_ban_non_regular_employment GER_lift_fracking_ban ARM_in_between_empires CHI_tencent_games_publisher SIA_packaging_empire SIA_beverage_empire SIA_thaibev_conquers_asean BLR_Potato_Empire
FIJ_focus_the_new_millennia_tax_reform_act FIJ_focus_post_coup_cleanup JAP_rare_earth_resilience SOV_economic_anti_terrorist_rosatom JAP_against_terrorist_financing GRN_focus_Air_Supremacy_Prioritization USA_focus_fire_support_supremacy
NKO_coal_energy_supermacy CHI_avic_reunification PER_unorthodox_approach IRQ_water_purification CZE_finish_repair_of_damage_after_communist_regime IND_strug_better_road""".split())
# read one by one: may be named, but the panel says that this is a political choice too
MARK=set("""SPR_faith_in_the_constitution PER_restore_faith_in_the_law USA_defunding_militarism IND_dem_greater_future IND_indonesias_future SAU_the_house_that_rules_the_kingdom BOL_crackdown_on_coca_production SOO_Revive_soviet_era_works
EST_the_estonian_party LBA_absolute_national_independence SIA_judicial_independence PER_grant_judicial_independence FRA_nationalization_of_steel ALG_arresting_extremists SYR_nationalize_oligarchic_holdings
ALG_nationalize_oligarchic_holdings ALG_break_the_oligarchs ALG_Get_rid_of_military_corrupt PER_uproot_the_oligarchs PER_reclaim_control CES_oligarchic_drift BLR_fight_the_oligarchs""".split())
# all names in the lists were read by hand. Never named: ethnic conflict, claims, repression, hostility to other countries, war criminals and extremists; and named as a political choice
NO=set("""Protect Serbian Rights|Re-Enlist Ratko Mladić|Bosniak-Led Government|Alija Izetbegović Legacy|Revive the Yugoslav Legacy|Yugoslav Cultural Revival|Draft a Federal Charter|Convene the Federation|Hunt Down Royals
Tolerate Radical Preachers|Control is Everywhere|Intimidate and Dominate|Our Claims South|Dropping Our Claims|Strengthen Mestizo Pride|Doctrine of Han Primacy|One System Declaration|One China Framework
Limit Freedom Of The Romani|Chechen Boeviks in Georgian Gorges|Release the Nokhchas|Raid Rustavi two!|Enosis Campaign|Extensive Riot Training|Acquire Riot Equipment|Affirm Claims on Aksai Chin|Push the Kashmir Question
Saddamism|Mojahedin-e Khalq|Contact the PIJ|Antagonize Iran|Antagonize Israel|Roberto Fiore|Simone di Stefano|Tricolour Flame|Respect the Flag and National Anthem
Japan Belongs to the Japanese|Emergency Powers Clause|Reassert Historical Grievances|Demand Reparations|Defend our Claims|Maintain Hardline Approach|End of Serbian Dominance|Attack the Left|Legacy of the KLA
Homogeneous State|No Refuge|Closed Borders|Groznyy Offensive|The Iraq War|Start the Fight For The Freedom of Ossetia|Preparing For War|Defensive Pact With Abkhazia|The Breakaway States
Protectorate Doctrine|The Overlapping Claims Area|Deal With Pro-Socialist Media|Iraq Leadership Problems|Reorganize The colectivos|Create National Militias|Favor Scripturalism|Sideline the Palestinians|Strongman Dream
Back the Strongman|Attempt Migration Control|The Father of Our Nation|Ask Iran To Return Planes|Spanish Reeducation|Council Of Peoples Commissars|Demand Andorra|Urban Preachers|Atheistic Schools|Empower City Rabbis|Fund the Halachic Education|Honor the Red Army|Workers' Councils Take Power|Empower Military Control|The Broad United Front|Utilize Afghan Labor|Openly Oppose to the Chinese Reform Road|Seizing U.S. Investments|Bouteflika's Health Crisis|Entrench Military Authority|Opportunity to Buy Off the Army""".replace('\n','|').split('|'))
# found by reading the descriptions: harmless name, but against democracy, for repression, against a language, drug trade, or the army's own rackets
NOI=set("""ITA_our_past SPR_the_old_ways BLR_Increase_funding_Almaz BLR_riot_finance BLR_military_police_training BLR_Impact_kgb CHI_OMG_mandarin_education CHI_warlord_temptation CHI_money_alliance
CHI_ranks_for_sale ROM_utilize_the_deep_state ISR_denounce_polisario_iran CHE_allow_narcotics_creat AST_cut_the_programs AST_stop_the_boats
BUL_countering_ecological_reactionism CHI_xinjiang_industrial_zones ISR_edumim_tourist_mall_center ISR_construct_the_wall_no_settlements HOL_economic_integration_malacca NKO_discredit_jang_seong_taek
SAU_investigate_the_east SWE_v_Migration_weaken_wages GER_question_the_climate SOV_weaken_the_banks BOL_undermine_the_media_luna ALG_exterminate_corruption""".split())
# found by reading the rewards (danger.py): a harmless name, but it changes the government, binds the country to others (guarantee, pact, foreign base, access for armies) or changes the army
NOI|=set("""SIA_ghosts_of_the_jungle RAJ_protect_asian_allies RAJ_partnership_with_armenia SIA_guarantee_maritime RAJ_support_neaplese_army COM_naval_treaty_with_china ISR_defence_pact_usa ISR_dont_form_the_national_guard ISR_cyrus_accords
GEO_iraq_stuff_prepare GEO_soviet_airbase GEO_russians_leave_abkhaz GEO_ukraine_verf JAP_allow_overseas_deployment JAP_international_missions JAP_revising_use_weapons ROM_reform_conscription CZE_remove_national_service SMA_contract_service
BOT_institute_partial_draft CHE_new_gover KOS_un_troop_bases KOS_deploy_the_army EGY_contact_cia GRE_piraeus GRE_british_bases_accord SOO_call_abkhazia ISR_support_our_pmcs HKG_purchase_non_lethal_weapons UKR_reform_national_guard""".split())
MK=set("""Non-Aligned|Eastern Alignment|US-NATO Alignment|Western Alignment|Align to NATO|NATO Focus|NATO Doctrine|The Smirnov Era|Ministry of State Security
Associated State of The CIS|Lukashenko|Impact of the KGB|Oppose Chavismo And Castroism|NATO's Arm In Latin America|The CIA's Door In Latin America|Condemn North Korea|Institute Partial Draft|Zimbabwe Border Fence
New Ichkeria|Respect Dudaev's Legacy|Return All Ichkerians To Homeland|Recognition of Palestine|National Security Architecture|Bow to the China Dream|Prepare Alaa|Gamal's Gamble|Conspiracy in Europe
Universal Suffrage Amendment|Identities of India|Strengthen Family Policy|End Proportional Representation|The Korean Left|The Serbians|Liechtenstein Traditionalism|Fürst von Liechtenstein|Preparing Prince Alois
Veto or Move|Heaven for Elites|Cementing Power|Dominance of DPS|Person of the Year in Organized Crime|Đukanović's Rule|Promote Songun|The 38th Parallel|Utilize The Deep State
Consolidating the Crown|The Palestine Question|The PAP|Mass Legalization|The Privy Council|The People's Alliance Rallies|Special Branch|Dealing with Anti-Globalization Protest|The Afghanistan Question
Expanding CIS Security Cooperation|Question NATO|Reduce our Commitment|Tolerate the EU|The Euro Question|The Centrist Union|The Republican Right|The Inevitable Parti|Neo-Gaullism
Pleasing Oligarchs|Empower Family Members|Supporting What Has Been Left|Influence Iraq and al-Sham|Influence North Africa|Influence South Asia|Side with Algeria|Reinforce Patronage Networks|Revisit the Alliance
Secure Wartime Control|Convert to the Euro|Replace Euro|Disband the National Guard|Path Towards European Union|The Southern Question|The Bolivian Right|Ignore LIFG|Abolish the Provinces
The Northern League|Giorgia Meloni|Matteo Renzi|Giuseppe Conte|Luigi di Maio|Ignazio La Russa|Roberto Maroni|Roberto Calderoli|Carlo Calenda
Forza Italia|L'Ulivo|Giuseppe Civati|Alfonso Pecoraro Scanio|Roberto Speranza|Grazia Francescato|Benedetto Della Vedova|Stefano Parisi|Nicola Fratoianni
Angelo Bonelli|Alessandro di Battista|Mara Carfagna|Lorenzo Fontana|Michela Vittoria Brambilla|Michele Boldrin|Giancarlo Giorgetti|Andrea Crippa|Attilio Carelli
Marco Cappato|Riccardo Molinari|Guido Crosetto|Allow Euthanasia|Foster Relationship In Europe|The Political Sphere""".replace('\n','|').split('|'))
NAMES=json.load(open(SP+'data/focname.json')) if os.path.exists(SP+'data/focname.json') else {}
def political(i):
    if NAMES.get(i) in NO or i in NOI:return True
    if i in OK or i in MARK:return False
    for t in(i,NAMES.get(i,'')):
        if RX.search(t):return True
        if WIDE and RY.search(t) and not RE.search(NAMES.get(i,'')):return True
        if WIDE>1 and RP.search(t) and not RE.search(NAMES.get(i,'')):return True
        if re.search('revolution',t,re.I) and not re.search('industr|green|digital|tech|energy|agri|econom|transport|educat|scien|medic',t,re.I):return True
    return False
def party(i):
    """also a political choice: the panel says so"""
    if i in MARK or i in('UKR_struggle_power','BOL_strengthen_the_media_luna','AST_deny_it','AST_kowtow_to_the_crown','AST_the_republic_question','AST_crossing_the_floor','AST_approaching_the_governor') or NAMES.get(i) in MK or re.match(r'leadership of|.* leadership$|(CSSD|ODS|ANO|US-DEU|KDU-CSL|TOP 09) program',NAMES.get(i,''),re.I):return True
    if i in OK:return False
    return any(RP.search(t) for t in(i,NAMES.get(i,''))) and not RE.search(NAMES.get(i,''))
# for the focuses behind the tested list (fill.py): nothing that is mostly about views of the world, the European Union as one country or the style of a government
RV=re.compile(r"""^(USoE|POTEF)|doctrine|falang|imperi|youth|resistance|patriot|collective|egalitar|civili[sz]ation|great.game|western|sphere$|america.first|(?<![a-z])soul|freedom|liberty|libert|federal|federation|leftist|rightist|(left|right).?wing|peoples?.s?.government|capitalis|our.system|our.way|our.values|moral|spirit(?!s.industr)
|great(er)?.power|superpower|glor|hegemon|heart.and|friend|ally(?![a-z])|allies|alliance|axis|treaty|(?<![a-z])nato|(?<![a-z])war(?![a-z])|warfare|sanction|embargo|neutral|foreign.policy|diploma|leader(?!ship.in)|cabinet|minister|parliament|senate|congress|constitut|reconcil|minorit|identity|heritage|tradition""".replace('\n',''),re.I)
def views(i):return any(RV.search(t) for t in(i,NAMES.get(i,''))) and not RE.search(NAMES.get(i,''))
# focuses behind the tested list: only those whose name clearly speaks of the economy, research, schools, health or building
RK=re.compile(r"school|educat|hospital|health|road|rail|highway|airport|harbou?r|bridge|housing|water|solar|wind|nuclear|reactor|power.plant|pipeline|hydro|dam(?![a-z])|metro|subway|research|innovat|develop|moderni[sz]|infrastr|internet|digital|broadband|telecom|satellite|space|aero|automo|car(?![a-z])|steel|alumin|coal|mining|mines?(?![a-z])|refiner|petro|chemic|pharma|electron|semicond|comput|software|silicon|robot|tour(is|)|hotel|fish|crop|wheat|dairy|livestock|food|forest|timber|cotton|textile|corrupt|subsid|privati|deregul|credit|loan|debt|currency|inflation|export|import|customs|tariff|growth|product|labou?r|employ|job|worker|wage|urban|cit(y|ies)|green|renewable|climate|environment|recycl|waste|logistic|shipping|shipyard|dock",re.I)
# they look good, but whole games end with a smaller economy: in Estonia every building then needs more workers, in tiny Transnistria a third factory takes the workers away from the office
TRAP=set('EST_fighting_unemployment EST_promote_mixed_economy PMR_aus_invest PMR_hun_invest'.split())
def econ(i):
    n=NAMES.get(i,i);return bool(RE.search(n) or RK.search(n))
# focuses that only open economic ones, read by hand: the others like them are the choice of the player
OP=set("""Fiscal Reform|Create New Ministries|Improve the Public Sector|Social Enterprises|Administrative Reform|Improve the Real|Seek Foreign Buy Outs|Expanding the Public Sector|Strengthen the Estonian Middle Class|Approach Eritrea|Approach Egypt|2nd Agrarian Reform|Reform the Judiciary|Local Firms|Empower Institutions|Further Chinese Civilian Projects|Work with Sonatrach|Create Indigenous Brand|Restoration Of Azerbaijan Fund|A Better Tomorrow|Armaments Renovation|No More Drugs|Work at All|CCID|New Markets|BRI Project Coordination Group|SMIC Zhangjiang Expansion|SMIC Advanced-Node Push|17+1 Cooperation Framework|Rome BRI Memorandum|Start a 5-year Plan|Obligations to Acceptance of MIR Cards|Empower the Regions|Regional Taxation|Sundhedskortets|The Gulf Cooperation Council|Expand the Interior Ministry|Mobilize the Working Class|Satisfy the Middle Class|Please the Upper Class|Expand the Universities|Autarky|Birth Of The African Union|Host The Union In [NIG.capital.GetCapitalVictoryPointName]|United Fight Against Diseases|Ongea Kiswahili|Gazprom Russia|Shell Operations|Hartz I|PSA's|Hartz II|Hartz III|Schroder's Legacy|Daimler Chrysler AG|Public Sector Support|The Kemendegari|Funds for the KPK|Decentralization|Promote Civil Activity|Care for the Elderly|Extraction Efforts in Semnan|IROST|IFDA|IMED|IBRC|Recover the Public Service|Safeguard Teachers Privileges|Great Projects|Reduce Expenses|Let Salaries Decrease|The Hybrid Revolution|Public Capital Injection|Invite New Lenders|Establish Deposit Protection|Bargaining with the Keiretsu|The Charter for Work-Life Balance|Reconstruction Policy|A Globalized Korea|A Responsible Power|ING Group Expansion Strategies|Shell's Speciality|Power Station Borsele Choice|Sinuiju-Dandong Commerce Corridor|Nutrition Programs|Acquiesce to Jangmadang|Admit the Donju|Overcome the Arduous March|National Recovery Plan|Resource Extraction|Rare Metal Exploitation|Emphasis on Self-Reliance|Increased Cooperation With the U.K.|Invite Samsung|Reverse Engineering|New Social Program|Continue EU Integration|Secure EU Funding|Improve Connections To EU Members|Improve Civil Administration|Bio Fuel|Maintain the Role of the State|Opening the Romanian Market|Opportunities For All Romanians|Decentralization of the State|Drive Liberalization Policies|Strengthen The Romanian Leu|Bolster Small Enterprise|Exploit Our Land|The Backbone of Romania|Power to Local Administrations|Internal Network Operators|Reforming Sberbank|Ministry of Human Resources Mandate|Secure Property Rights|Red Zone Visa Freezes|Platinum Tier Privileges|The Saudization Quotas|MSCI Emerging Markets Inclusion|The Aramco IPO|Ergneti Market|Minifundios|Sector Servicios Español|Long Walks On The Beach|A Keynesian Take|Comercio Español|Acquire British Companies|Energía Española|Repsol Acquisitions|Bio Azul|Idai Nature|Minería Española|Invite The ICMM|El Oro Negro|The OEI|Canaries Islands Drilling|Attract Start-Ups|Gold Reserve Expansion|Attract Japanese Partners|Form PostNord|Host International Mediation Summit|Restructure the AP Funds|National Transparency Law|Swiss Precision Engineering|SMR Initiative|Floating Exchange Rate|Every Region of the Country|Deeper Prosperity|Renaissance of Status|The Foundation|Global Consulting State|A Thriving Rural Scene|Case-By-Case Intervention|Clean Westminster|Cutting Blue Tape|Cutting Red Tape|Where Are My Dice?|Yellow Tape Fixes|Encouraging Organ Donors|Less Red Tape|Middle Man Programs|The Salesman Approach|The Osmium Act|American Deals|Shell|Vaccinate The Poor|Council Of International Corporations""".split("|"))
def opener(i):return NAMES.get(i,i) in OP and not party(i) and not views(i)
def plain(i):
    """an economic focus without politics, so the panel may name it although no whole game was played with it"""
    return not party(i) and not views(i) and econ(i)
QUIET={'custom_effect_tooltip','effect_tooltip','tooltip','limit','trigger','ai_chance','name','log','custom_trigger_tooltip'}
def eff(b,s,ev,other=False):
    for a,_,z in b or ():
        if a in QUIET:continue
        s.add(a)
        if a=='country_event' and not other:
            i=z if isinstance(z,str) else next((q for k,_,q in z if k=='id'),None)
            if i:ev.add(i)
        elif isinstance(z,list):eff(z,s,ev,other or bool(re.fullmatch('[A-Z]{3}',a or '')) or (a or '').startswith(('every_','random_','for_each')) and 'country' in a)
C={}
def evbad(i,E,d=0):
    """words of an event that nobody can avoid: what it does at once, and what every one of its answers does"""
    if i in C:return C[i]
    C[i]=set()
    if i not in E or d>3:return C[i]
    im,op,tr,c,once=E[i];s=set();ev=set()
    for b in im:eff(b,s,ev)
    r=s&HARD;L=[]
    for e in ev:r|=evbad(e,E,d+1)
    for b in op:
        s=set();ev=set();eff(b,s,ev);q=s&HARD
        for e in ev:q|=evbad(e,E,d+1)
        L.append(q)
    if L and all(L):r|=set().union(*L)
    C[i]=r;return r
def why(x,E,i=None):
    if i is not None and political(i):return {'politics'}
    if i=='IND_indonesias_future':return set()   # its late event changes the president only if the conservatives already govern
    if not isinstance(x['rw'],list):return set()
    s=set();ev=set();eff(x['rw'],s,ev);r=s&HARD
    for e in ev:r|=evbad(e,E)
    return r
if __name__=='__main__':
    import focusdata,focussim,collections
    T,F=focusdata.load(focusdata.SP+'md203');E=focussim.evindex(focusdata.SP+'md203');n=o=0;c=collections.Counter();ex=collections.defaultdict(list)
    for i,x in F.items():
        w=why(x,E,i);p=bool(focusx.words(x['rw'] if isinstance(x['rw'],list) else [])&focusx.POLIT);n+=bool(w);o+=p
        if w and not p:
            for k in w:c[k]+=1;ex[k].append(i)
    print(len(F),'focuses; old rule stops',o,'new rule',n);print(c.most_common(60));print({k:v[:4] for k,v in ex.items()})
_SE={}
def scripted(root):
    """name -> content of Millennium Dawn's scripted effects"""
    if root not in _SE:
        import glob,pickle
        from pdx import parse
        f=f'{SP}data/seff_{root}.pkl'
        G=sorted(glob.glob(f'{SP}{root}/common/scripted_effects/*.txt'))
        if os.path.exists(f) and os.path.getmtime(f)>max(map(os.path.getmtime,G)):_SE[root]=pickle.load(open(f,'rb'))
        else:
            d={}
            for g in G:
                for k,_,v in parse(open(g,encoding='utf-8-sig',errors='replace').read()):
                    if k and isinstance(v,list):d[k]=v
            t=f'{f}.{os.getpid()}';pickle.dump(d,open(t,'wb'));os.replace(t,f);_SE[root]=d
    return _SE[root]
_IN=re.compile(r'^(hidden_effect|CONTROLLER|OWNER|ROOT|THIS|PREV|PREV\.PREV|capital_scope|(every|random)_\w*state\w*|\d+|for_loop_effect|while_loop_effect|AND)$',re.I)
def price(b,root='md203',st=None,deep=0):
    """billions that a reward takes out of the treasury at once, also inside Millennium Dawn's own building effects; of several branches the dearest one counts.
    Prices that grow with the economy are left out"""
    E=scripted(root);st={'c':0.0,'skip':False} if st is None else st;s=0.0;last=0.0
    def num(z):
        try:return float(z)
        except (ValueError,TypeError):return None
    def pair(v):
        """the variable and the number of { a = 1 } or { var = a value = 1 }"""
        d={a:z for a,_,z in v}
        return (d['var'],d.get('value')) if 'var' in d else next(iter(d.items()),(None,None))
    for k,op,v in b:
        if k=='set_temp_variable' and isinstance(v,list):
            a,z=pair(v)
            if a in('treasury_change','debt_change'):n=num(z);st['c']=0.0 if n is None else n*(-1 if a=='treasury_change' else 1)
            elif a=='skip_payment':st['skip']=num(z)==1
        elif k in('multiply_temp_variable','divide_temp_variable','add_to_temp_variable','subtract_from_temp_variable') and isinstance(v,list):
            a,z=pair(v)
            if a in('treasury_change','debt_change'):
                n=num(z);f=-1 if a=='treasury_change' else 1
                if n is None:st['c']=0.0
                elif k[0]=='m':st['c']*=n
                elif k[0]=='d':st['c']/=n or 1
                elif k[0]=='a':st['c']+=f*n
                else:st['c']-=f*n
        elif k in('modify_treasury_effect','modify_debt_effect') and v=='yes':s+=st['c'];st['c']=0.0
        elif k in('add_to_variable','subtract_from_variable') and isinstance(v,list):
            a,z=pair(v);n=num(z)
            if a in('treasury','debt') and n is not None:s+=n*(-1 if a=='treasury' else 1)*(1 if k[0]=='a' else -1)
        elif k in('if','else_if','else') and isinstance(v,list):
            if k=='if':s+=last;last=0.0
            if st['skip'] and 'skip_payment' in repr([x for x in v if x[0]=='limit']):continue
            last=max(last,price([x for x in v if x[0]!='limit'],root,dict(st),deep))
        elif k=='random_list' and isinstance(v,list):
            W=[(num(a),q) for a,_,q in v if num(a) is not None and isinstance(q,list)];t=sum(w for w,_ in W) or 1
            s+=sum(w*price(q,root,dict(st),deep) for w,q in W)/t
        elif isinstance(v,list):
            if k and _IN.match(k):s+=price(v,root,st,deep)
        elif v=='yes' and k in E and deep<6:s+=price(E[k],root,st,deep+1)
    return s+last
