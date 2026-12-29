"""which Millennium Dawn effects, triggers and variables the mod uses, and where they are defined"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import re,glob,sys,collections
S=HERE;M=sys.argv[1]
own=set();txt=''
for p in glob.glob(M+'/common/**/*.txt',recursive=True):
    t=re.sub(r'#.*','',open(p,encoding='utf-8-sig').read());txt+=t+'\n';own|=set(re.findall(r'^(\w+) *= *\{',t,re.M))
calls=collections.Counter(re.findall(r'\b(\w+) = (?:yes|no)\b',txt))
D={}
for d in('scripted_effects','scripted_triggers'):
    for p in sorted(glob.glob(S+f'md203/common/{d}/*.txt')):
        for n in re.findall(r'^(\w+) *= *\{',open(p,encoding='utf-8-sig',errors='ignore').read(),re.M):D.setdefault(n,(d,p.split('md203/')[1]))
print('EFFECTS AND TRIGGERS OF MILLENNIUM DAWN THAT ARE CALLED')
for n,c in sorted(calls.items()):
    if n in D and n not in own:print(f'{n} | {c}x | {D[n][1]}')
