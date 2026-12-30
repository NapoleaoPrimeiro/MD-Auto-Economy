"""Millennium Dawn's national focus trees for the simulator: every focus with its cost, conditions and reward (parsed once, kept in a cache file in my own scratch folder)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,glob,pickle,collections
SP=HERE;sys.path.insert(0,SP)
from pdx import parse
def one(f):
    t=parse(open(f,encoding='utf-8-sig',errors='replace').read());c={k:v for k,_,v in t if k and k[0]=='@'};trees=[];foc={}
    def add(b,shared):
        d={}
        for k,o,v in b:d.setdefault(k,[]).append(v)
        i=d.get('id',['?'])[0];cost=d.get('cost',['10'])[0];cost=float(c.get(cost,cost)) if isinstance(cost,str) else 10.0
        foc[i]=dict(id=i,cost=cost,pre=[[z for y,_,z in p if y=='focus'] for p in d.get('prerequisite',[])],mx=[z for p in d.get('mutually_exclusive',[]) for y,_,z in p if y=='focus'],
            av=d.get('available',[None])[0],by=d.get('bypass',[None])[0],br=[x for x in d.get('allow_branch',[]) if isinstance(x,list)],rw=d.get('completion_reward',[[]])[0],sel=d.get('select_effect',[None])[0],will=d.get('ai_will_do',[None])[0],
            file=os.path.basename(f),shared=shared,c=c)
        return i
    for k,_,b in t:
        if k=='focus_tree':
            ids=[];sh=[];co=[];df='no';n='?'
            for a,_,x in b:
                if a=='focus':ids.append(add(x,False))
                elif a=='shared_focus':sh.append(x)
                elif a=='country':co=x
                elif a=='default':df=x
                elif a=='id':n=x
            trees.append(dict(id=n,file=os.path.basename(f),country=co,ids=ids,shared=sh,default=df,c=c))
        elif k in('shared_focus','joint_focus') and isinstance(b,list):add(b,True)
    return trees,foc
def load(root):
    p=SP+'focus_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the lines below
    from multiprocessing import Pool
    sys.setrecursionlimit(10000);T=[];F={}
    with Pool(4) as q:
        for a,b in q.imap_unordered(one,sorted(glob.glob(root+'/common/national_focus/*.txt'),key=lambda f:-os.path.getsize(f)),1):T+=a;F.update(b)
    kids=collections.defaultdict(list)
    for i,x in F.items():
        if x['shared']:
            for g in x['pre']:
                for q in g:kids[q].append(i)
    for t in T:
        todo=list(t['shared']);seen=set(t['ids'])
        while todo:
            i=todo.pop()
            if i in seen or i not in F:continue
            seen.add(i);t['ids'].append(i);todo+=kids.get(i,[])
    pickle.dump((T,F),open(p,'wb'));return T,F
if __name__=='__main__':
    import time;t=time.time();T,F=load(SP+(sys.argv[1] if len(sys.argv)>1 else 'md203'));print(len(T),'trees',len(F),'focuses',round(time.time()-t),'s')
    for x in T:
        if x['id'] in('generic_focus',) or 'artsakh' in x['file'] or 'cuba' in x['file']:print(x['id'],x['file'],len(x['ids']),'default',x['default'],str(x['country'])[:120])
