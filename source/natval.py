"""natval.py : turns the effects of a decision into the numbers the mod's judge understands"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,collections,re,json;sys.path.insert(0,HERE)
import natdec,natlist,glob
from pdx import parse
SP=HERE
def ideas(root):
    I={}
    for f in sorted(glob.glob(SP+root+'/common/ideas/*.txt')):
        for a,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
            if a!='ideas' or not isinstance(b,list):continue
            for c,_,x in b:
                if not isinstance(x,list):continue
                for n,_,y in x:
                    if isinstance(y,list):I[n]={p:q for k,_,z in y if k=='modifier' and isinstance(z,list) for p,_,q in z if isinstance(q,str)}
    return I
if __name__=='__main__':
    import pickle,os
    root='md203';N,_=natlist.clean(root,True);S=collections.defaultdict(dict)
    for l in open('data/nat1.jsonl'):
        r=json.loads(l)
        for k,v in r.get('seen',{}).items():S[k][r['t']]=v
    print(len(S),'decisions seen');I=ideas(root)
    def sh(b):
        o=[]
        for k,op,v in b:
            if k in('log','custom_effect_tooltip','newline','tooltip','hidden_effect') and not isinstance(v,list):continue
            o.append(f'{k}{op if op!="=" else "="}'+('{'+' '.join(sh(v))+'}' if isinstance(v,list) else str(v)))
        return o
    for n in sorted(S,key=lambda n:(N[n]['d']['_file'],n)):
        if len(sys.argv)>1 and not re.search(sys.argv[1],N[n]['d']['_file']+' '+n):continue
        d=N[n]['d'];print(f"\n{n} [{d['_file']}] cost={d.get('cost')} days={d.get('days_remove',0)} wait={d.get('days_re_enable')} once={d.get('fire_only_once')} {dict(list(S[n].items())[:3])}")
        for k in('complete_effect','remove_effect','modifier'):
            if d.get(k):print('  ',k,' '.join(sh(d[k]))[:420])
        ids={str(v) if isinstance(v,str) else dict((a,z) for a,_,z in v).get('idea') for k,v in N[n]['eff'] if k in('add_ideas','add_timed_idea','add_idea') or k=='add_ideas'}
        for i in ids:
            if i in I:print('   idea',i,I[i])
