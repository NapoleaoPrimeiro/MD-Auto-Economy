"""survey10.py OUT MODDIR|none YEARS PART PARTS [root] : every country, one line each, sorted later. Runs one slice of the list."""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,json,math,time
sys.path.insert(0,HERE)
import run10,world;sys.modules['__main__'].Data=world.Data
import stress
out,mod,yr,part,parts=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);root=sys.argv[6] if len(sys.argv)>6 else 'md203'
T=[t for t,_ in sorted(json.load(open(HERE+'gdp0.json')).items(),key=lambda x:-(x[1] if isinstance(x[1],(int,float)) else 0))]
f=open(out,'w')
import collections
bad=collections.Counter();sw0=run10.World.step_week
def sw(W,h):
    r=sw0(W,h)
    if mod!='none' and 'v06' not in mod and 'MDAE_open' in W.main.v:stress.health(W,bad)
    return r
run10.World.step_week=sw
for t in T[part::parts]:
    bad.clear()
    try:
        W,o=run10.run(t,yr,None if mod=='none' else mod,root=root,auto=mod=='none' or 'v06' in mod)
        v=W.main.v;p=dict(getattr(W,'prot',{}));g=[x['gdp'] for x in o];st=[x.get('stab',0) for x in o];k=5200/max(v['gdp_total'],.05)
        im=dict(W.imfn) if getattr(W,'imfn',None) else {}
        u=dict(W.unk.most_common(9));u.update(W.unkT.most_common(9));f.write(json.dumps(dict(tag=t,bad=dict(bad),unk=u,wn={k:c for k,c in W.warn.most_common(9)},g0=g[0],g5=g[min(5,len(g)-1)],g=g[-1],stab=round(st[-1],2),low=round(min(st),2),rev=p.get('revolts',0),war=p.get('civil wars',0),debt=round(100*v.get('debt',0)/v['gdp_total']),bal=round(v['treasury_rate']*k,1),infl=round(v.get('inflation_rate_var',0),2),pp=round(W.main.ex['pp']),idle=round(100*W.idleciv/max(W.totciv,1e-9)),dry=W.main.ex.get('ndry',0),imf=im,warn=str(W.warn.most_common(2))[:120]))+'\n')
    except Exception as e:
        import traceback;f.write(json.dumps(dict(tag=t,err=traceback.format_exc()[-300:]))+'\n')
    f.flush()
f.write('{"done":1}\n');f.close()
