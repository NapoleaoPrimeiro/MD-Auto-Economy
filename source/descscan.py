"""descscan.py LIST.json .. : descriptions of listed focuses that speak about dictatorship, repression, ethnic groups or hostility, to read them by hand"""
import json,re,glob,sys,focsafe,focusdata,focussim
loc={}
for r in('md','md203'):
    for f in glob.glob(r+'/localisation/english/*.yml'):
        for m in re.finditer(r'^\s*([\w.\-]+_desc):\d*\s*"(.*)"',open(f,encoding='utf-8-sig',errors='ignore').read(),re.M):loc.setdefault(m[1],m[2])
B=re.compile(r"(democracy (brought|has failed|failed|is weak)|away from (it|democracy)|end(ing)? democracy|fasci|dictator|authoritar|totalitar|supremac|ethnic|purge|cleans|deport|expel|minorit|jihad|sharia|caliph|junta|martial law|one.party|single.party|suppress|crush|censor|propagand|secret police|political (opponent|prison|rival)|opposition|dissent|dissid|protesters|demonstrat|riot|traitor|enemies of the|kurd|uyghur|xinjiang|tibet|palestin|settler|settlement|occup|annex|irredent|reclaim|our rightful|lost territor|separatis|cult of|great leader|worship|crackdown|iron fist|torture|execut(e|ion)s?\b|nuclear (weapon|bomb|deterr)|ballistic|insurgen|invade|invasion|subjugat|assassin|coup\b|silenc|eliminat|death squad|militia|mercenar|blackmail|bribe|launder|smuggl|drug|opium|traffick|slave|child soldier)",re.I)
seen=set();n=0
for p in sys.argv[1:]:
    F=json.load(open(p))
    for t,l in sorted(F.items()):
        for i in l:
            if i in seen:continue
            seen.add(i);d=loc.get(i+'_desc','');m=B.search(d)
            if m and focsafe.NAMES.get(i) not in focsafe.NO:
                n+=1;a=max(0,m.start()-110);print(f'{t[:14]:14s}|{focsafe.NAMES.get(i,i)}{"*" if focsafe.party(i) else ""}|{i}| ..{d[a:m.end()+110]}'.replace('\\n',' '))
print(n,'of',len(seen))
