"""natrev.py [min] [files] : review list: decisions that are worth something, with their title, price, conditions and everything the translator did not count"""
import json,collections,sys,re,glob,natcomp,natlist,gen10m,aidec
SP=natcomp.SP
def loc(root='md203'):
    L={}
    for f in glob.glob(SP+root+'/localisation/english/**/*.yml',recursive=True)+glob.glob(SP+root+'/localisation/english/*.yml'):
        for l in open(f,encoding='utf-8-sig',errors='replace'):
            m=re.match(r'\s*([\w.\-]+):\d*\s+"(.*)"',l)
            if m:L[m[1]]=m[2]
    return L
def worth(f='data/nw1.jsonl'):
    M={};C={}
    for l in open(f):
        r=json.loads(l)
        for y,o in r.get('r',{}).items():
            for n,z in o.items():
                if n!='_' and (n not in M or z[0]>M[n][0]):M[n]=(z[0],r['t'],y,z)
    return M
if __name__=='__main__':
    lo=float(sys.argv[1]) if len(sys.argv)>1 else .01;natcomp.setup();N,_=natlist.clean('md203',True);M=worth();L=loc();S=collections.defaultdict(dict);CAT=aidec.load(SP+'md203')[1]
    for l in open('data/nat1.jsonl'):
        r=json.loads(l)
        for k,v in r.get('seen',{}).items():S[k][r['t']]=v[0]
    R=sorted((n for n in M if M[n][0]>=lo and n in N),key=lambda n:(N[n]['d']['_file'],-M[n][0]));f0=None;k=0
    for n in R:
        d=N[n]['d']
        if len(sys.argv)>2 and not re.search(sys.argv[2],d['_file']):continue
        if d['_file']!=f0:f0=d['_file'];print('##',f0)
        c=natcomp.Comp('md203',d);c.lines();fl=sorted({(v if isinstance(v,str) else next((z for a,_,z in v if a=='flag'),'?')) for q,v in N[n]['eff'] if q in('set_country_flag','set_global_flag','clr_country_flag')});ev=[v if isinstance(v,str) else next((z for a,_,z in v if a=='id'),'?') for q,v in N[n]['eff'] if q in('country_event','news_event')]
        z=M[n][3];k+=1
        print(f"{n} | {L.get(n,'?')[:60]} | {M[n][0]:.2f} {M[n][1]} g{z[1]:.2f} s{z[2]:.2f} m{z[3]:.2f} PP{z[4]:g} ${z[5]:g} | {'seen '+str(min(S[n].values())) if n in S else '-'}{' once' if d.get('fire_only_once')=='yes' else ''}{' d'+str(d['days_remove']) if 'days_remove' in d else ''}{' w'+str(d['days_re_enable']) if 'days_re_enable' in d else ''}{' FL '+','.join(fl) if fl else ''}{' EV '+','.join(map(str,ev)) if ev else ''}{' VAR '+','.join(map(str,c.vars)) if c.vars else ''}")
    print(k,'decisions')
