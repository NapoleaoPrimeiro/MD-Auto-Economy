"""readme.py : the README from one source (readme15.md, numbers in data/numbers.json): md() for the web page, txt() for the file next to the mod"""
import re,json,textwrap,os
SP=os.path.dirname(os.path.abspath(__file__))+'/'
def source():
    s=open(SP+'readme15.md',encoding='utf-8').read();N=json.load(open(SP+'data/numbers.json'))
    for k,v in N.items():s=s.replace('§'+k+'§',v)
    left=re.findall('§[A-Z_0-9]+§',s);assert not left,left
    return s
def md():return source().replace('<!--web-->','')
def txt(width=100):
    s=source();o=[]
    s='\n'.join(l for l in s.split('\n') if '<!--web-->' not in l)
    s=re.sub(r'\[`([^`]*)`\]\([^)]*\)',r'"\1"',s);s=re.sub(r'\[([^\]]*)\]\((https?://[^)]*)\)',lambda m:m[1] if m[1].startswith('http') else f'{m[1]} ({m[2]})',s)
    s=s.replace('**','').replace('`','"');head=None;n=0
    for l in s.split('\n'):
        if l.startswith('#'):
            t=l.lstrip('# ').strip()
            if t.startswith('How it is made'):head='skip';continue
            head=None;n=0;o+=['',t.upper()] if o else [t.upper()];continue
        if head=='skip':continue
        if l.startswith('|'):
            c=[x.strip() for x in l.strip('|').split('|')]
            if set(l)<=set('|-: ') or c[0]=='Goal':continue
            o+=textwrap.wrap(f'- {c[0]}: {c[1]} {c[2]}',width,subsequent_indent='  ');continue
        m=re.match(r'(\d+)\. (.*)',l)
        if m:n+=1;o+=textwrap.wrap(f'{n}. {m[2]}',width,subsequent_indent='   ');continue
        if l.startswith('- '):o+=textwrap.wrap(l,width,subsequent_indent='  ');continue
        if l.startswith('> '):l=l[2:]
        if not l.strip():
            if o and o[-1]!='' and not o[-1].isupper():o.append('')
            continue
        o+=textwrap.wrap(l,width)
    t='\n'.join(o);t=re.sub(r'\n{3,}','\n\n',t);return t.strip()+'\n'
if __name__=='__main__':print(txt())
