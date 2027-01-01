"""evprice.py [min=0.3] : events whose answers cost a fixed number of billions while another answer costs clearly less (both versions of Millennium Dawn)"""
import sys,glob,re,json,collections
sys.path.insert(0,'.')
import focsafe
from pdx import parse
O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);mn=float(O.get('min',.3))
def load(root):
    R={}
    for f in sorted(glob.glob(f'{root}/events/*.txt')):
        for k,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
            if k not in('country_event','news_event') or not isinstance(b,list):continue
            i=next((z for a,_,z in b if a=='id'),None);op=[q for a,_,q in b if a=='option' and isinstance(q,list)]
            if i and len(op)>1:R[i]=(f.split('/')[-1],[(next((z for a,_,z in q if a=='name'),None),round(focsafe.price([x for x in q if x[0] not in('ai_chance','trigger','name','log')],root),2),any(a=='trigger' for a,*_ in q)) for q in op],b)
    return R
if __name__=='__main__':
    A,B=load('md203'),load('md');n=0
    src=collections.defaultdict(set)
    for r in('md203',):
        for f in glob.glob(f'{r}/common/on_actions/*.txt'):
            s=open(f,encoding='utf-8-sig',errors='replace').read()
            for m in re.finditer(r'^\s*(\d+)\s*=\s*([\w.]+)',s,re.M):src[m[2]].add(f.split('/')[-1][:-4]+':'+m[1])
    for i,(f,op,b) in A.items():
        p=[x[1] for x in op]
        if max(p)-min(p)>=mn and (src.get(i) or 'all' in sys.argv):
            n+=1;q=[x[1] for x in B[i][1]] if i in B else None;print(i,f[:-4][:26],'prices',p,'' if q==p else f'2.1: {q}','from',sorted(src.get(i,[]))[:3],'| condition on answers' if any(x[2] for x in op) else '')
    print(n,'events')
