"""useless.py [root=md203] [list=data/foclist.json] : listed focuses that neither help the economy themselves nor open a listed focus that does"""
import sys,json,re,collections;sys.path.insert(0,'.')
import focsafe,focusdata
O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a);ROOT=O.get('root','md203');_,X=focusdata.load(focsafe.SP+ROOT);N=focsafe.NAMES
# commands and variables that the economy feels
ECO=re.compile(r"treasury|debt|factory|factories|office|infrastructure|internet|network|agricult|farm|building|productiv|tax|growth|econom|corrupt|political_power|stability|research|tech|resource|trade|power_plant|reactor|energy|fuel|oil|steel|expenditure|invest|busines|literacy|educat|health|social|bureau|unemploy|employ|worker|monthly_pop|population|interest|inflation|currency|gdp|budget|cost|consumer|construction|railway|silo|port|dockyard|slot|microchip|composite|synthetic|renew|solar|wind|hydro|nuclear|offsite|conglomerat|industr|banks|farmers|unions|efficien|civilian",re.I)
def words(b,o):
    for k,op,v in b:
        if k in('log','custom_effect_tooltip','tooltip','newline','limit','localization_key'):continue
        o.append(k or '')
        if isinstance(v,list):words(v,o)
        elif isinstance(v,str):o.append(v)
    return o
import trapscan
def mods(i):
    """modifiers of the national spirits a focus gives"""
    o=[]
    for s,n,z in trapscan.walk(X[i]['rw'] if isinstance(X[i]['rw'],list) else [],[]):
        o+=[n[4:]] if n[:4]=='var ' else list(trapscan.ID.get(n,{}))
    return o
def eco(i):
    if focsafe.econ(i):return True
    w=words(X[i]['rw'],[]) if isinstance(X[i]['rw'],list) else []
    return any(ECO.search(z) for z in w) or any(ECO.search(m) for m in mods(i))
if __name__=='__main__':
    L=json.load(open(O.get('list','data/foclist.json')));n=0
    for t,l in sorted(L.items()):
        S=[i for i in l if i in X];good={i for i in S if eco(i)};ch=True
        while ch:
            ch=False
            for i in S:
                if i in good:
                    for g in X[i]['pre']:
                        for q in g:
                            if q in S and q not in good:good.add(q);ch=True
        u=[i for i in S if i not in good];n+=len(u)
        if u:print(f'{t} {len(u)}/{len(l)}:',' | '.join(f'{l.index(i)+1}. {N.get(i,i)}' for i in u)[:700])
    print(n,'of',sum(map(len,L.values())))
