"""static check of the complete mod folder:  check10.py DIR   (names must exist in Millennium Dawn 2.0.3 and in the dev version)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import re,glob,os,sys,pickle
S=HERE;sys.path.insert(0,S)
from pdx import parse
M=sys.argv[1].rstrip('/')+'/MD_Auto_Economy/' if len(sys.argv)>1 else S+'build/full/MD_Auto_Economy/'
err=[]
def E(*a):err.append(' '.join(map(str,a)));print('  !!',*a)
def names(f):return set(re.findall(r'^#+ `?(\w+)`?',open(S+f,errors='ignore').read(),re.M))
DOC={ver:names(root+'/resources/documentation/triggers_documentation.md') |
         names(root+'/resources/documentation/effects_documentation.md')
     for ver,root in (('2.0.3','md203'),('dev','md'))}
print('documented names',{k:len(v) for k,v in DOC.items()})
def words(root):
    c=S+'words_'+os.path.basename(root)+'.pkl'
    if os.path.exists(c):return pickle.load(open(c,'rb'))
    W=set();DEF=set()
    for p in glob.glob(root+'/common/**/*.txt',recursive=True)+glob.glob(root+'/events/*.txt')+glob.glob(root+'/history/**/*.txt',recursive=True)+glob.glob(root+'/interface/*.gfx'):
        t=re.sub(r'#.*','',open(p,encoding='utf-8-sig',errors='ignore').read());W|=set(re.findall(r'[\w]+',t))
        if '/scripted_' in p:DEF|=set(re.findall(r'^(\w+) *= *\{',t,re.M))
    pickle.dump((W,DEF),open(c,'wb'));return W,DEF
MD={'2.0.3':words(S+'md203'),'dev':words(S+'md')}
print('Millennium Dawn words',{k:(len(a),len(b)) for k,(a,b) in MD.items()})
own='';T={}
for p in glob.glob(M+'common/**/*.txt',recursive=True)+glob.glob(M+'events/*.txt'):
    raw=open(p,encoding='utf-8').read();s=re.sub(r'"[^"\n]*"','""',raw);s=re.sub(r'#.*','',s);own+=s+'\n';d=0
    for i,l in enumerate(s.split('\n'),1):
        d+=l.count('{')-l.count('}')
        if d<0:E('bracket',p,i);break
    if d:E('brackets',os.path.basename(p),d)
    if re.search(r'[^\x00-\x7f]',s):E('odd character in',p)
    if '\t ' in raw or ' \t' in raw:pass
    T[os.path.basename(p)]=parse(raw)
DEFS={k for k,_,v in T['MDAE_effects.txt']+T['MDAE_triggers.txt']+T.get('MDAE_focus_effects.txt',[]) if k and k.startswith('MDAE')}
from collections import Counter
counts=Counter(re.findall(r'^(MDAE_\w+) = \{',own,re.M))
dup=[k for k in DEFS if counts[k]>1]
if dup:E('defined twice',dup)
# input: part of a collection; on_daily: on_actions of the game; nuclear_facility: the level of a building, asked in a state
STRUCT=set('''immediate integer ratio add_namespace country_event id title desc picture option is_triggered_only name hidden_effect N Y T [T] input on_daily nuclear_facility limit if else else_if effect value add subtract multiply divide max min mod var flag days clamp round NOT OR AND compare array index name text trigger localization_key allowed icon priority visible available cost fire_only_once complete_effect ai_will_do factor modifier on_weekly on_monthly on_actions defined_text building size level type instant_build include_locked target ROOT PREV THIS FROM no yes hidden_effect custom_effect_tooltip tooltip while_loop_effect break end start always count_triggers less_than greater_than equals idea amount exporter resource mission'''.split())
ARR={'THIS.energy_load_sharing_nations','ROOT.energy_load_sharing_nations','energy_load_sharing_nations','global.printing_money_nations'}
GUARDED={'corporate_tax_transition_check','population_tax_transition_check'} # only inside a meta_effect that runs when treasury_rate_with_interest exists
SETV={'set_variable','set_temp_variable','add_to_variable','subtract_from_variable','multiply_variable','divide_variable','add_to_temp_variable','subtract_from_temp_variable','multiply_temp_variable','divide_temp_variable','clamp_variable','clamp_temp_variable','round_variable','round_temp_variable','check_variable','modulo_temp_variable','has_equipment','has_game_rule','focus_progress','swap_ideas','add_to_array','remove_from_array','is_in_array'}
TAGS=set(re.findall(r'^\s*([A-Z][A-Z0-9]{2})\s*=',''.join(open(f,errors='ignore').read() for f in glob.glob(S+'md203/common/country_tags/*.txt')),re.M))
LOC={k for f in glob.glob(S+'md203/localisation/**/*_l_english.yml',recursive=True)+glob.glob(S+'md/localisation/**/*_l_english.yml',recursive=True) for k in re.findall(r'^\s*([\w.\-]+):\d*\s*"',open(f,encoding='utf-8-sig',errors='ignore').read(),re.M)}
print('tags',len(TAGS),'texts of Millennium Dawn',len(LOC))
# conditions that the game makes itself: the level of every building (asked in a state) and the popularity of every ideology
def kids(folder,ver):return {k for f in glob.glob(S+{'2.0.3':'md203','dev':'md'}[ver]+'/common/'+folder+'/*.txt') for a,_,z in parse(open(f,encoding='utf-8-sig',errors='ignore').read()) if isinstance(z,list) for k,_,v in z if isinstance(v,list)}
MADE={v:kids('buildings',v)|kids('ideologies',v)|{'OVERLORD','CONTROLLER','controller','ruling_only'} for v in DOC}   # OVERLORD, CONTROLLER: scopes of the game; ruling_only: part of has_country_leader
seen={}
def guard(v):
    """which version a block is for: it asks for MDAE_new_version itself"""
    for x in v:
        if len(x)==3 and x[0]=='MDAE_new_version':return 'dev'
        if len(x)==3 and x[0]=='NOT' and isinstance(x[2],list) and any(len(y)==3 and y[0]=='MDAE_new_version' for y in x[2]):return '2.0.3'
def walk(L,par,inv,ver=None,meta=False):
    for x in L:
        if len(x)<3 or x[0] is None:continue
        k,o,v=x
        if par=='is_power_balance_in_range' and k in('id','range'):continue   # its two parts
        if par in('meta_effect','meta_trigger') and re.fullmatch('[A-Z]{3,8}',k) and isinstance(v,str):continue   # a blank to fill in: the text of the command holds it as [NAME]
        if not inv and k not in STRUCT and not k.startswith(('MDAE_','mdt_','var:')) and not re.match(r'^[\d.\-]+$',k):seen.setdefault(k,set()).add((par,ver,meta))
        if isinstance(v,list):walk(v,k,inv or k in SETV,(guard(v) if k in('AND','limit') else None) or ver,meta or k in('meta_trigger','meta_effect'))
for f,t in T.items():walk(t,f,False)
def known(k,ver):
    W,DF=MD[ver];return k in DOC[ver] or k in DF or k.lower() in DOC[ver] or k in ARR or k in TAGS or k in MADE[ver] or ver=='2.0.3' and k in GUARDED
late=set()
for k in sorted(seen):
    bad=[v for v in DOC if not known(k,v)]
    if not bad:continue
    # a name that one version does not know must stand in a block that is read at run time, and there never in the part for that version
    w=sorted({p for p,ver,meta in seen[k] if not meta or ver in bad or len(bad)==len(DOC)})
    if w:E('unknown command in',' and '.join(bad)+':',k,'inside',w[:4])
    else:late.add(k)
print('names of one version only, all read at run time:',sorted(late))
called=set(re.findall(r'\b(MDAE_\w+) = yes',own));miss=[c for c in called if c not in DEFS]
if miss:E('called but not defined',miss)
unused=[d for d in DEFS if d not in called and d not in('MDAE_weekly','MDAE_monthly_report')]
print('defined but never called',unused)
# every other name in the scripts must exist in Millennium Dawn
ids=set(re.findall(r'[A-Za-z_]\w+',re.sub(r'\b(mdt|MDAE)_\w+','',own)))
for ver in MD:
    W,DF=MD[ver];un=sorted(i for i in ids if i not in W and i not in STRUCT and i not in DOC[ver] and i.lower() not in DOC[ver])
    print('names not found in',ver,un)
# texts
KEYS={}
for lang in('english','braz_por','french','german','japanese','korean','polish','russian','simp_chinese','spanish'):
    b=open(f'{M}localisation/{lang}/MDAE_l_{lang}.yml','rb').read()
    if b[:3]!=b'\xef\xbb\xbf':E('no BOM',lang)
    s=b.decode('utf-8-sig');L=s.split('\n')
    if L[0]!=f'l_{lang}:':E('header',L[0])
    KEYS[lang]={}
    for l in L[1:]:
        if not l:continue
        m=re.fullmatch(r' (\w+):0 "(.*)"',l)
        if not m:E('bad text line',lang,l[:80]);continue
        k,v=m.groups()
        if k in KEYS[lang]:E('text twice',k)
        KEYS[lang][k]=v
        if '"' in v or '$' in re.sub(r'\$([\w.\-]+)\$',lambda m:'' if m[1] in LOC else m[0],v):E('quote or dollar in',k)
        if v.count('§')%2 or len(re.findall(r'§[A-Z]',v))!=v.count('§!'):E('colours',lang,k,v[:80])
        if v.count('[')!=v.count(']'):E('brackets in text',k)
SL={k for x in T['MDAE_scripted_localisation.txt'] for a,_,z in x[2] if a=='name' for k in [z]}
W3,D3=MD['2.0.3']
setvars=set(re.findall(r'(?:set_variable|add_to_variable) = \{ (MDAE_\w+)',own))
for lang,K in KEYS.items():
    need=set(re.findall(r'(?:title|desc|name) = (MDAE_ev_\w+)',own))|{z for z in re.findall(r'localization_key = ([\w.\-]+)|custom_effect_tooltip = ([\w.\-]+)',own) for z in z if z}
    for z in need:
        if z not in K and z not in LOC:E('missing text',lang,z)
    for n,ic in re.findall(r'^\t(MDAE_\w+) = \{\n\t\ticon',open(M+'common/decisions/MDAE_decisions.txt').read(),re.M) and [(n,'') for n in re.findall(r'^\t(MDAE_\w+) = \{',open(M+'common/decisions/MDAE_decisions.txt').read(),re.M)]:
        for z in(n,n+'_desc'):
            if z not in K:E('missing text',lang,z)
    for k,v in K.items():
        for f in re.findall(r'\[([^\]?]+)\]',v):
            if f not in SL:E('no such live text',f,'in',k)
        for f in re.findall(r'\[\?(\w+)',v):
            if f.startswith('MDAE_'):
                if f not in setvars:E('panel shows a variable that is never set:',f)
            elif f not in W3 and f not in('political_power','stability'):E('panel variable unknown',f)
if KEYS['english'].keys()!=KEYS['braz_por'].keys():E('languages differ')
for k in KEYS['english']:
    a=sorted(re.findall(r'\[[^\]]+\]',KEYS['english'][k]));b=sorted(re.findall(r'\[[^\]]+\]',KEYS['braz_por'][k]))
    if a!=b:E('different fields',k,set(a)^set(b))
gfx=set(re.findall(r'(?:icon|picture) = (GFX_\w+)',own));miss=[g for g in gfx if g not in W3 and g.replace('GFX_','') not in W3]
if miss:E('icons',miss)
# windows: every one that is opened exists, every one that exists is opened, and Millennium Dawn does not use the name
EVT=T.get('MDAE_events.txt',[]);ids={z for k,_,v in EVT if k=='country_event' for a,_,z in v if a=='id'};fired=set(re.findall(r'country_event = (mdae\.\d+)',own))
if ids!=fired:E('windows opened and windows defined differ',ids^fired)
for v,(W_,_) in MD.items():
    if 'mdae' in W_:E('the name mdae is used in',v)
print('windows',sorted(ids))
print('texts',len(KEYS['english']),'icons',len(gfx));print('PROBLEMS',len(err));sys.exit(bool(err))
