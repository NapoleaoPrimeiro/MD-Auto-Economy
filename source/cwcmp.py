import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import json,collections
SP=HERE+'cw/'
def load(n):
    c=collections.Counter();d=json.load(open(SP+n))
    for f in d['files']:
        name=str(f.get('file') or '')
        if 'MDAE' in name:
            for e in f['errors']:c[(name.split('/')[-1],e['category'],e['severity'],e['message'][:140])]+=1
    return c
a,b=load('out_prev.json'),load('out.json')
print('my files: before',sum(a.values()),'now',sum(b.values()))
print('new or more:');[print('  ',k,a.get(k,0),'->',b[k]) for k in b if b[k]>a.get(k,0)]
k=collections.Counter()
for x,n in b.items():k[(x[1],x[2])]+=n
print(k.most_common())
