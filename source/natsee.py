"""natsee.py NAMES|regex [len] : everything about a few decisions: conditions, effects, ideas"""
import sys,re,natlist,natval,natcomp
N,_=natlist.clean('md203',True);I=natval.ideas('md203');L=int(sys.argv[2]) if len(sys.argv)>2 else 500
def strip(t):return re.sub(r'log = "?\[GetDateText\]: \[\w+\.GetName\]: (Decision |decision )?[\w. ]*?"? (?=\w+ = )|custom_effect_tooltip = \S+ ?|custom_trigger_tooltip = ','',t)
for n in N:
    if not re.fullmatch(sys.argv[1],n):continue
    d=N[n]['d'];print(f"\n== {n} [{d['_file']}] PP={d.get('cost')} days={d.get('days_remove',0)} wait={d.get('days_re_enable')} once={d.get('fire_only_once')}")
    for k in('allowed','visible','available','custom_cost_trigger','complete_effect','remove_effect','modifier'):
        if d.get(k):print('  ',k+':',strip(natcomp.raw(d[k]))[:L])
    for i in sorted({v if isinstance(v,str) else next((z for a,_,z in v if a=='idea'),'') for k,v in N[n]['eff'] if k in('add_ideas','add_timed_idea','add_idea')}):
        if i in I:print('   idea',i,I[i])
