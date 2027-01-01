"""cross21.py LIST.json : are the focuses of the 2.0.3 lists still harmless with the scripts of 2.1, and do they still exist there?"""
import sys,json;sys.path.insert(0,'.')
import focsafe,focusdata,focussim
N=focsafe.NAMES;L=json.load(open(sys.argv[1]));L=L.get('203',L);own=set(json.load(open('data/foclist21.json')))
_,A=focusdata.load(focsafe.SP+'md203');T,B=focusdata.load(focsafe.SP+'md');E=focussim.evindex(focsafe.SP+'md');ids={t['id']:set(t['ids']) for t in T}
bad=gone=n=0
for t,l in sorted(L.items()):
    if t in own:continue
    g=[i for i in l if i not in B]
    if g:gone+=len(g);print(t,'not in 2.1:',len(g),'of',len(l),[N.get(i,i) for i in g][:8])
    for i in l:
        if i in B:
            n+=1;w=focsafe.why(B[i],E,i)
            if w:bad+=1;print('  !!',t,N.get(i,i),i,w)
print(n,'checked;',gone,'gone;',bad,'not harmless in 2.1')
