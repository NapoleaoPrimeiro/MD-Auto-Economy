"""danger.py [root=md203] [list=data/foclist.json] : listed focuses whose reward (or an event behind it) speaks of guarantees, elections, coups, other governments, volunteers or foreign bases; to be read by hand"""
import sys,json,re,collections;sys.path.insert(0,'.')
import focsafe,focusdata,focussim
O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);ROOT=O.get('root','md203');_,X=focusdata.load(focsafe.SP+ROOT);E=focussim.evindex(focsafe.SP+ROOT);N=focsafe.NAMES
D=re.compile(r"guarant|killswitch|coup(?!l)|junta|(^|_)path(_|$)|communis|monarch|dictat|volunteer|military_access|docking|naval_base_effect|martial|referend|snap_election|hold_election|start_election|new_election|set_leader|regime|uprising|insurg|rebel|secess|independen|autonom|subject|puppet|war_goal|wargoal|declare|sanction|terror|militia|mercenar|assassin|suspend|dissolv|abolish|constitution|ultimatum|demand_|invade|invasion|occup|blockade|nuclear_weap|nuke|withdraw|expel|leave_|join_|faction_",re.I)
QU={'log','custom_effect_tooltip','tooltip','newline','limit','localization_key','ai_chance','trigger','name'}
def words(b,o,ev,d=0):
    for k,op,v in b:
        if k in QU:continue
        o.add(k or '')
        if k in('country_event','news_event'):
            i=v if isinstance(v,str) else next((q for z,_,q in v if z=='id'),None)
            if i and k=='country_event':ev.add(i)
        if isinstance(v,list):words(v,o,ev,d+1)
        elif isinstance(v,str) and not re.fullmatch(r'-?[\d.]+',v):o.add(k+'='+v if k in('set_country_flag','clr_country_flag','add_ideas','set_global_flag') else v)
def scan(i):
    s=set();ev=set()
    if isinstance(X[i]['rw'],list):words(X[i]['rw'],s,ev)
    r={w for w in s if D.search(w)};e=set()
    for z in ev:
        if z in E:
            im,op,*_=E[z];q=set();f=set()
            for b in list(im)+list(op):words(b,q,f)
            e|={z+':'+w for w in q if D.search(w)}
    return r,e
if __name__=='__main__':
    L=json.load(open(O.get('list','data/foclist.json')));n=0
    for t,l in sorted(L.items()):
        for i in l:
            if i not in X:continue
            r,e=scan(i)
            if r or e:n+=1;print(f"{t[:16]:16s} {l.index(i)+1:3d} {'PARTY ' if focsafe.party(i) else ''}{N.get(i,i)[:38]} [{i}]",' '.join(sorted(r))[:170],'| events:',' '.join(sorted(e))[:140] if e else '')
    print(n)
