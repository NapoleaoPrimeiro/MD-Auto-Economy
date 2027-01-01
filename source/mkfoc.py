"""mkfoc.py [write] [trim=no] : the final lists of national focuses.
Every tree takes its winner of the whole games (data/fc2.json) and behind it the other economic focuses (data/fill3.json); a mixed list (mkmix.py) takes its place where it was clearly better (data/raf3.jsonl).
Chains that do better right at the start come first (data/promo_final.json). Australia's later trees and the trees of 2.1 come from their own files. Names and descriptions were read by hand (readnames.py, openers.py, descscan.py); what focsafe.py forbids is left out, and trim.py takes out what does nothing for the economy"""
import json,sys,os,collections,focsafe,focusdata,focussim,flist,trim
def diff(a,b):
    """mean difference in log-% over the games both played, number of games, standard error"""
    k=[q for q in a if q in b];d=[flist.score(a[q])-flist.score(b[q]) for q in k]
    if not d:return None
    m=sum(d)/len(d);return m,len(d),(sum((z-m)**2 for z in d)/max(len(d)-1,1)/len(d))**.5
def rows(f):
    G=collections.defaultdict(lambda:collections.defaultdict(dict))
    for r in flist.rows(f):G[r['tree']][r['k'] if r['k'] in('none','live') else r['k'][4:]][(r['t'],r['s'])]=r['Y']
    return G
def ok(root):
    _,X=focusdata.load(focsafe.SP+root);E=focussim.evindex(focsafe.SP+root);return lambda i:i in X and not focsafe.why(X[i],E,i) and i not in focsafe.TRAP
def join(a,b,ok):
    o=[]
    for i in list(a)+list(b):
        if i not in o and ok(i):o.append(i)
    return o
if __name__=='__main__':
    W=json.load(open('data/fc2.json'));F=json.load(open('data/fill3.json'));old=ok('md203');new=ok('md');M={x['tree']:x['L'] for x in map(json.loads,open('data/mix_lists.jsonl')) if x['k']=='mix'};o={}
    for t,l in W.items():o[t]=join(l,F.get(t,[]),old)
    for t,d in sorted(rows('data/raf3.jsonl').items()):
        z={n:diff(d['mix'],d[n]) for n in('fill','live','none') if n in d and 'mix' in d};y=diff(d['fill'],d['none']) if 'none' in d and 'fill' in d else None
        m=z.get('fill') and z['fill'][1]>=3 and z['fill'][0]>5 and z['fill'][0]>1.2*z['fill'][2]
        if m:o[t]=join(M[t],o[t],old)
        print(f"{t:34s} {'MIX ' if m else 'fill'}",'  '.join(f'mix-{n} {a[0]:+6.1f} ±{a[2]:4.1f} ({a[1]})' for n,a in z.items() if a),f'  fill-none {y[0]:+6.1f} ±{y[2]:4.1f} ({y[1]})' if y else '')
    for t,l in json.load(open('data/fcau.json')).items():
        f=f'data/fillaub_{t}.json';o[t]=join(l,json.load(open(f)).get(t,[]) if os.path.exists(f) else [],old)
    F=json.load(open('data/fill21b.json'));n={t:join(l,F.get(t,[]),new) for t,l in json.load(open('data/fc21a.json')).items()}
    # chains that do better right at the start (promo.py, promo3.py): each one won whole games against the list without the move
    P=json.load(open('data/promo_final.json')) if os.path.exists('data/promo_final.json') else {}
    for t,c in P.get('203',{}).items():o[t]=join(c,o[t],old)
    for t,c in P.get('21',{}).items():n[t]=join(c,n[t],new)
    m=next((a[5:] for a in sys.argv if a.startswith('trim=')),'')
    if m!='no':
        V=trim.worth(['data/fill1_V.json','data/fill0_V.json']);XO=focusdata.load(focsafe.SP+'md203')[1];XN=focusdata.load(focsafe.SP+'md')[1];a=sum(map(len,o.values()))+sum(map(len,n.values()))
        for t in o:o[t]=trim.trim(t,o[t],XO,V,P.get('203',{}).get(t,()))[0]
        # the trees of 2.1 share most focuses with those of 2.0.3: their worths come from there
        for t in n:n[t]=trim.trim(t,n[t],XN,V,P.get('21',{}).get(t,()))[0]
        print('without use for the economy:',a-sum(map(len,o.values()))-sum(map(len,n.values())))
    print(len(o),'trees',sum(map(len,o.values())),'focuses; 2.1:',len(n),'trees',sum(map(len,n.values())))
    w=next((a[4:] for a in sys.argv if a.startswith('out=')),None)
    if w:json.dump({'203':o,'21':n},open(w,'w'))
    if 'write' in sys.argv:json.dump(o,open('data/foclist.json.new','w'));os.replace('data/foclist.json.new','data/foclist.json');json.dump(n,open('data/foclist21.json.new','w'));os.replace('data/foclist21.json.new','data/foclist21.json');print('written')
