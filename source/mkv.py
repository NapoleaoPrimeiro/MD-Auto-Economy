"""mkv.py BASE.json NAME '{"param":value}' .. : builds versions that differ from a base setting (four at a time); keeps every setting in data/sets.json"""
import json,sys,subprocess,os,shutil
from multiprocessing.pool import ThreadPool
b=json.load(open(sys.argv[1]));A=sys.argv[2:];S=json.load(open('data/sets.json')) if os.path.exists('data/sets.json') else {};J=[]
for n,p in zip(A[::2],A[1::2]):
    q={**b,**json.loads(p)};S[n]=q;J.append((n,q))
KNOWN=set(json.loads(subprocess.run([sys.executable,'-c','import json,dsl;print(json.dumps(list(dsl.P)))'],capture_output=True,text=True,env={k:v for k,v in os.environ.items() if k!='MDP'}).stdout))
bad=[(n,k) for n,q in J for k in q if k not in KNOWN and k.removeprefix('g_') not in KNOWN and k.removeprefix('n_') not in KNOWN]
if bad:print('UNKNOWN PARAMETERS',bad);sys.exit(1)
json.dump(S,open('data/sets.json','w'))
def one(j):
    n,q=j;d=os.getcwd()+'/build/'+n;shutil.rmtree(d,ignore_errors=True) if n in S else None   # a failed build must not leave an older version under the same name
    r=subprocess.run([sys.executable,'gen10e.py',os.getcwd()+'/build/'+n],env=dict(os.environ,MDP=json.dumps(q)),capture_output=True,text=True)
    return n,r.returncode,r.stderr[-400:]
with ThreadPool(4) as p:
    R=p.map(one,J)
bad=[r for r in R if r[1]];print('built',' '.join(n for n,c,_ in R if not c));[print('FAILED',n,e) for n,_,e in bad];sys.exit(1 if bad else 0)
