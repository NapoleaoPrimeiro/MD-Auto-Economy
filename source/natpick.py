"""natpick.py : decides which special decisions go into the mod and writes natchoice.json (name -> reason when left out)"""
import json,re,collections,natlist,natcomp,natval,natrev,gen10m,aidec,sys
LO=.02
# by hand, after reading them: what they really are is not the economy
HAND=[(r'EU_join_the_euro_decision','tested in whole games: see euro.py'),(r'HOL_add_dutchaid|HOL_remove_dutchaid|AFRICA_(adopt|remove)_the_cfa_franc|CHI_princeling.*|SOV_added_.*|SUB_.*|BOS_eu_open_negotiations|CZE_call_a_press_conference|FRA_invest_in_NEPAD.*','gives another country influence, or is foreign policy'),
(r'AB_.*|usa_homeland_security_act|NIG_naval_patrol.*|SAU_intel.*|SAU_storm.*|FRA_(terrorism|dismantle|end_state).*|VEN_.*farc|ABK_.*|.*_crack_down_on_muslim.*|GCC_.*|police_investments_decision|utilize_the_military_decisions|generic_form_paramilitary_units|CHI_sco.*|MB_.*|HEZ_.*|EH_.*|NATO.*|SWE_launch_total_defence|SOV_(Prepare_the|Train_spec|operation).*|propose_.*|request_MNNA.*|GER_(purge|.*course|.*Course|multinational|military).*','police, army or security'),
(r'generic_initiate_.*_5_year_plan','holds productivity back for five years'),
(r'USA_(pull|expand_our_op|sell_mining|start_asteroid).*|.*asteroid.*|POL_moon_house_project|ITA_setup_lunar_base|POL_polsa.*','space'),
(r'BRM_(minor|moderate|major)_funding','three times out of four it costs 100 Political Power'),
(r'ALG_negotiate_with_generals|BRA_decision_gatter_.*|POL_.*_revert|SAU_(mbs|pc|shura).*|SER_.*|SYR_.*|TAJ_.*|TUR_(call_out|hire_gul|recall_gul|kurdish).*|SIN_(replace|enact).*|RAJ_settle_gujarat_unrest|PER_(request_pahlavi|mobilize|cultural|increase_gov|civil_lib|appease|promotion|crack_down|expand_workers|wealth).*|ITA_(legalize|use_force|repeal|protect).*|NIG_hold_off.*|BOS_(end_brcko|register_defence|pass_jmbg).*|CZE_(focus_on_the_economy|stay_in_the_welfare_state|prepare_).*|lsp_.*|HOL_grey_(nvu|pvv|vvd|cda1|cda2|pvda1|pvda2).*|TUR_victory_over_mafia|BOS_(canton|coll|conc|gain|invoke|monitor|offer|phase|police|reject|sign|forced|request).*|IRQ_smuggle.*|CZE_(quarrel|we_are_the_leaders).*|PER_(nationalize|open_borders|secular).*|ARM_.*shadow.*','politics inside the country'),
(r'discourage_population_growth_decision|promote_reduced_spending_campaigns|give_up_observer_status|African_Union_leave_the_union','gives nothing'),(r'develop_oil_greenland|develop_resources_.*','its conditions are written in a way the documentation of the game does not know'),(r'USA_give_tax_break','the mod sets the taxes itself')]
def main():
    natcomp.setup();A,_=natlist.clean('md203',True);B,_=natlist.clean('md',True);I={**natval.ideas('md'),**natval.ideas('md203')};M={}
    for f in('data/nw1.jsonl','data/nw2.jsonl','data/nwm.jsonl'):
        for n,z in natrev.worth(f).items():
            if n not in M or z[0]>M[n][0]:M[n]=z
    import gen10f;jap={x[1] if isinstance(x[1],str) else '' for x in gen10f.SLUMPS};C={};c=collections.Counter()
    for n in sorted(set(A)|set(B)):
        x=(A.get(n) or B.get(n));d=x['d'];why=''
        for rx,w in HAND:
            if re.fullmatch(rx,n):why=w;break
        if not why and n in jap:why='the mod does this one already'
        if not why:
            t=natcomp.raw(d.get('available') or [])
            if re.search(r'custom_override_tooltip = \{[^{}]*(\{[^{}]*\})?[^{}]*always = no',t) or re.search(r'^always = no|(?<![\w=] )\balways = no\b',re.sub(r'\w+ = \{[^{}]*\}','',t)):why='the player cannot press it'
        if not why:
            q=' '.join(natcomp.raw(z['d'].get('modifier') or []) for z in(A.get(n),B.get(n)) if z)
            for k,v in x['eff']:
                i=v if isinstance(v,str) else next((z for a,_,z in v if a in('idea','add_idea')),'')
                q+=' '+' '.join(I.get(i,{}))
            if re.search(r'(nationalist|communism|democratic|fascism|neutrality|salafist|jihadist)_drift',q):why='politics inside the country'
        if not why and n not in gen10m.CHILD:
            if n not in M:why='not in a list of a country' if n in A else ''
            elif M[n][0]<LO:why='too small or costs more than it gives'
            if n not in A:why='only in the next version of Millennium Dawn, not measured'
        C[n]=why;c[why or 'IN']+=1
    json.dump(C,open('natchoice.json','w'),indent=0);print(c);return C,M
if __name__=='__main__':
    C,M=main();L=natrev.loc()
    if len(sys.argv)>1:
        N,_=natlist.clean('md203',True);O=natrev.worth('data/nw1.jsonl')
        for n in sorted((n for n in C if not C[n]),key=lambda n:(N[n]['d']['_file'],n)):
            if sys.argv[1]=='new' and n in O and O[n][0]>=LO:continue
            z=M.get(n,(0,'?','',[0]*6));print(f"{n} | {L.get(n,'?')[:50]} | {z[0]:.2f} {z[1]} PP{z[3][4]:g} ${z[3][5]:g}")
