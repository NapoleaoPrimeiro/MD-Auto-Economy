"""showf.py [root=md203] ID.. : the script of a focus (without position, ai_will_do and search filters) and of the events behind it"""
import sys,re,glob
R=next((a[5:] for a in sys.argv[1:] if a.startswith('root=')),'md203');ids=[a for a in sys.argv[1:] if '=' not in a]
def block(s,a):
    d=0;i=s.index('{',a)
    for k in range(i,len(s)):
        if s[k]=='{':d+=1
        elif s[k]=='}':
            d-=1
            if d==0:return s[a:k+1]
    return s[a:]
F={f:open(f,encoding='utf-8-sig',errors='replace').read() for f in glob.glob(R+'/common/national_focus/*.txt')}
def strip(b,names):
    for n in names:
        while True:
            m=re.search(r'(?m)^[ \t]*'+n+r'\s*=\s*\{',b)
            if not m:break
            q=block(b,m.start());b=b.replace(q,'',1)
    return re.sub(r'\n\s*\n+','\n',b)
for i in ids:
    for f,s in F.items():
        for m in re.finditer(r'(?m)^[ \t]*(?:shared_|joint_)?focus\s*=\s*\{',s):
            b=block(s,m.start())
            if re.search(r'(?m)^\s*id\s*=\s*'+re.escape(i)+r'\s*(#.*)?$',b):
                print('###',i,f.split('/')[-1]);print(strip(b,['ai_will_do','search_filters','offset'])[:2600]);break
