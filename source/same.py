"""same.py A B YEARS TAGS|N : do two builds do exactly the same (every log line, every yearly number)?"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,time,random
sys.path.insert(0,HERE)
from multiprocessing import Pool
import run10,world;sys.modules['__main__'].Data=world.Data
def one(a):
    tag,yr,A,B=a;out=[]
    try:
        for m in(A,B):run10.run.lm=0;W,o=run10.run(tag,yr,m);out.append((list(W.logs),o,W.main.ex['pp'],dict(W.built)))
        a,b=out;i=next((i for i,(x,y) in enumerate(zip(a[0],b[0])) if x!=y),None)
        return tag,a==b,len(a[0]),None if a==b else (i,a[0][i] if i is not None else '',b[0][i] if i is not None else '')
    except Exception as e:return tag,None,0,str(e)[:90]
if __name__=='__main__':
    t=time.time();A,B,yr=sys.argv[1],sys.argv[2],float(sys.argv[3]);G=json.load(open(HERE+'gdp0.json'))
    T=sys.argv[4].split(',') if not sys.argv[4].isdigit() else ['USA','CHI','RAJ','GER','ITA','JAP','SOV','EST','KUW','BAR']+random.Random(5).sample([x for x in G],int(sys.argv[4]))
    T=list(dict.fromkeys(T))
    with Pool(4,maxtasksperchild=10) as p:R=list(p.imap_unordered(one,[(x,yr,A,B) for x in sorted(T,key=lambda t:-G[t][0])],chunksize=1))
    ok=sum(r[1] is True for r in R);print(len(R),'countries,',ok,'exactly the same,',sum(r[2] for r in R),'log lines compared, time',round(time.time()-t))
    for r in R:
        if r[1] is not True:print('  ',r)
