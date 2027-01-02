"""natunk.py : clean decisions the translator cannot price, with the effects it does not know"""
import natcomp,natlist,natrev,json,collections
natcomp.setup();N,_=natlist.clean('md203',True);L=natrev.loc();S=collections.defaultdict(dict)
for l in open('data/nat1.jsonl'):
    r=json.loads(l)
    for k,v in r.get('seen',{}).items():S[k][r['t']]=v[0]
f0=None
for n in sorted(N,key=lambda n:(N[n]['d']['_file'],n)):
    c=natcomp.Comp('md203',N[n]['d']);q=c.lines()
    if not c.unknown:continue
    if N[n]['d']['_file']!=f0:f0=N[n]['d']['_file'];print('##',f0)
    print(n,'|',L.get(n,'?')[:50],'| PP',N[n]['d'].get('cost'),'|','seen' if n in S else '-','|',','.join(c.unknown))
