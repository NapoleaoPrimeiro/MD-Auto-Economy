"""jit.py : translates the game scripts into Python source instead of nested small functions. Same results, faster.
import it after pdx; everything it does not know keeps the old way (pdx.Lang)"""
import re,math
import pdx
from pdx import Lang,Scope,Fr,Tok,isnum
CODE={}     # source -> code object; a parent process that has played once hands them to all games
PLAIN=re.compile(r'[A-Za-z_][A-Za-z0-9_]*$')
O_eff,O_trig,O_maths=Lang.eff,Lang.trig,Lang.maths
def RR(x):return round(x,5) if isinstance(x,float) else (round(float(x),5) if isinstance(x,int) else x)
def NUM(x):return x.id if isinstance(x,Scope) else 0.0 if x is None else x
def EQ(x,y):
    x,y=NUM(x),NUM(y)
    if isinstance(x,str) or isinstance(y,str):return x==y
    return abs(x-y)<1e-6
class Back(Exception):pass
class Gen:
    def __init__(g,L):g.L=L;g.k=[];g.t=0
    def K(g,o):g.k.append(o);return f'k{len(g.k)-1}'
    def tn(g):g.t+=1;return f'_{g.t}'
    # ---- values: returns (source, constant or None)
    def ex(g,x,c):
        L=g.L
        if isinstance(x,list):return g.math(x,c),None
        if x is None:return '0.0',0.0
        if x[0]=='@' and x in c:
            y=c[x]
            if isinstance(y,str) and isnum(y):return g.num(float(y))
            return g.ex(y,c)
        if isnum(x):return g.num(float(x))
        x=x.split('?')[0]
        if x.startswith('var:'):return g.ex(x[4:],c)
        if x in('yes','no'):return ('1.0',1.0) if x=='yes' else ('0.0',0.0)
        if PLAIN.match(x) and x!='id' and x not in('THIS','PREV','ROOT','FROM','OWNER','CONTROLLER') and not re.fullmatch(r'[A-Z][A-Z0-9]{2}',x):
            if x in L.engvar:return f'{g.K(L.engvar[x])}(s,f)',None
            return f"(_ if (_:=Tg('{x}')) is not None else vg('{x}',0.0))",None
        if x[:7].lower()=='global.' and PLAIN.match(x[7:]) and x[7:]!='id' and x[7:] not in L.engvar:return f"Gg('{x[7:]}',0.0)",None
        m=re.match(r'^(THIS|PREV|ROOT)\.([A-Za-z_][A-Za-z0-9_]*)$',x)
        if m and m[2]!='id' and m[2] not in L.engvar and not L.scopeword(m[2]):
            if m[1]=='THIS':return f"vg('{m[2]}',0.0)",None
            if m[1]=='PREV':return f"(f.p or f).s.v.get('{m[2]}',0.0)",None
            return f"(_.v.get('{m[2]}',0.0) if (_:=L.root_scope) else 0.0)",None
        m=re.match(r'^([a-z_]+)@([A-Za-z0-9_]+)$',x)
        if m and m[1] in L.atvar:return f"{g.K(L.atvar[m[1]])}(s,'{m[2]}',f)",None
        return f'{g.K(L.val(x,c))}(f)',None
    def num(g,y):return (repr(y),y) if y==y and abs(y)<1e300 else (g.K(y),y)
    def math(g,b,c,r='0.0'):
        i=0
        while i<len(b):
            k,o,v=b[i];i+=1
            if k=='tooltip':continue
            if k=='value':r=g.ex(v,c)[0]
            elif k=='add':r=f'({r}+{g.ex(v,c)[0]})'
            elif k=='subtract':r=f'({r}-{g.ex(v,c)[0]})'
            elif k=='multiply':r=f'({r}*{g.ex(v,c)[0]})'
            elif k=='divide':
                e,q=g.ex(v,c)
                if q:r=f'({r}/{e})'
                else:d=g.tn();r=f'({r}/{d} if ({d}:={e}) else DZ())'
            elif k in('max','min'):
                e,_=g.ex(v,c);a=g.tn();d=g.tn();r=f"({d} if ({d}:={e}){'>' if k=='max' else '<'}({a}:={r}) else {a})"
            elif k in('mod','modulo'):
                e,_=g.ex(v,c);d=g.tn();r=f'(fmod({r},{d}) if ({d}:={e}) else 0.0)'
            elif k=='clamp':
                q={a:z for a,_,z in v}
                if 'min' in q:e,_=g.ex(q['min'],c);a=g.tn();d=g.tn();r=f'({d} if ({d}:={e})>({a}:={r}) else {a})'
                if 'max' in q:e,_=g.ex(q['max'],c);a=g.tn();d=g.tn();r=f'({d} if ({d}:={e})<({a}:={r}) else {a})'
            elif k=='round':r=f'float(floor({r}+.5))'
            elif k=='if':
                ch=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):ch.append((b[i][0],b[i][2]));i+=1
                a=g.tn();s='';els=False
                for kk,vv in ch:
                    lim=[z for y,_,z in vv if y=='limit'];body=g.math([z for z in vv if z[0]!='limit'],c,a)
                    if lim:s+=f'{body} if {g.mc(lim[0],c)} else '
                    else:s+=body;els=True;break
                r=f'(({a}:={r}),({s if els else s+a}))[1]'
            elif k in g.CP:
                e,_=g.ex(v,c);a=g.tn()
                r=f"(1.0 if {r}{g.CP[k]}{e} else 0.0)" if g.CP[k][0] in'<>' else f"(1.0 if abs({r}-{e}){'<' if k=='equals' else '>='}1e-9 else 0.0)"
            elif k=='lerp':
                d={q:z for q,_,z in v};a=g.tn();r=f"(({a}:={r})+({g.ex(d['to'],c)[0]}-{a})*{g.ex(d['alpha'],c)[0]})"
            elif k=='every_collection':
                name=[z for y,_,z in v if y in('named_collection','input')];lim=[z for y,_,z in v if y=='limit'];rest=[z for z in v if z[0] not in('named_collection','input','limit')]
                h=Gen(g.L);cd=h.mc(lim[0],c) if lim else None;x=h.math(rest,c,'r')
                r=f"COLL({(name[0] if name else '')!r},{g.K(h.make('def F(f,r):'+chr(10)+' s=f.s;v=s.v;vg=v.get'+chr(10)+(f' if not {cd}:return r'+chr(10) if cd else '')+f' return {x}'+chr(10)))},{r},f)"
            else:raise Back(k)
        return r
    CP=dict(greater_than='>',less_than='<',greater_than_or_equals='>=',less_than_or_equals='<=',equals='=',not_equals='!')
    def mc(g,lim,c):
        L=g.L
        if not any(k=='value' for k,_,_ in lim) and not any(k.lower() in('and','or','not') and isinstance(z,list) and any(q[0]=='value' for q in z) for k,_,z in lim):return g.cond(lim,c)
        return f'{g.K(L.mcond(lim,c))}(f)'
    # ---- conditions
    def cond(g,b,c):
        P=[];i=0;b=pdx.hoist(b)
        while i<len(b):
            k,o,v=b[i];i+=1
            if k in('if','else_if','else'):
                ch=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):ch.append((b[i][0],b[i][2]));i+=1
                s='';els=False
                for kk,vv in ch:
                    lim=[z for y,_,z in vv if y=='limit'];q=g.cond([z for z in vv if z[0]!='limit'],c)
                    if lim:s+=f'{q} if {g.cond(lim[0],c)} else '
                    else:s+=q;els=True;break
                P.append(f"({s if els else s+'True'})");continue
            x=g.c1(k,o,v,c)
            if x:P.append(x)
        return 'True' if not P else P[0] if len(P)==1 else '('+' and '.join(P)+')'
    def c1(g,k,o,v,c):
        L=g.L
        if k=='tooltip':return None
        if k in('AND','hidden_trigger','custom_trigger_tooltip','custom_override_tooltip'):return g.cond([z for z in v if z[0]!='tooltip'],c)
        if k in('NOT','OR'):
            t=[x for x in (g.c1(*z,c) for z in v) if x]
            if k=='NOT':return '(not '+('False' if not t else t[0] if len(t)==1 else '('+' or '.join(t)+')')+')'
            return 'False' if not t else t[0] if len(t)==1 else '('+' or '.join(t)+')'
        if k=='always':return 'True' if v=='yes' else 'False'
        if k in('if','else_if','else') and isinstance(v,list):return g.cond([('if',o,v)],c)
        if k=='check_variable':return g.chk(v,c)
        if k is None:raise Back('none')
        h=L.trig1(k,o,v,c)
        return f'{g.K(h)}(f)' if h else None
    def nm(g,e,q):
        if q is not None:return e
        a=g.tn();return f'({a} if ({a}:={e}).__class__ is float else NUM({a}))'
    def chk(g,v,c):
        CM={'less_than':'<','greater_than':'>','equals':'=','not_equals':'!','less_than_or_equals':'<=','greater_than_or_equals':'>='}
        d={a:z for a,_,z in v}
        if ('var' in d and 'value' in d) or 'compare' in d:
            if 'var' not in d or 'value' not in d:q=[z for z in v if z[0] not in('compare','tooltip')][0];d={**d,'var':q[0],'value':q[2]}
            a,b,o=d['var'],d['value'],CM[d.get('compare','equals')]
        elif len(v)==1:
            if v[0][1] is None:a,b,o=v[0][0],'0','!'
            else:a,b,o=v[0][0],v[0][2],v[0][1]
        else:
            t=[g.chk([z],c) for z in v if z[0]!='tooltip'];return 'True' if not t else '('+' and '.join(t)+')'
        (x,p),(y,q)=g.ex(a,c),g.ex(b,c)
        if o in('<','>'):
            r=g.num(q-1e-9 if o=='<' else q+1e-9)[0] if q is not None else f"({g.nm(y,q)}{'-' if o=='<' else '+'}1e-9)"
            return f'({g.nm(x,p)}{o}{r})'
        if o in('<=','>='):return f'({g.nm(x,p)}{o}{g.nm(y,q)})'
        if q is not None:a=g.tn();r=f'(abs({a}-{y})<1e-6 if ({a}:={x}).__class__ is float else EQ({a},{y}))'
        else:r=f'EQ({x},{y})'
        return f'(not {r})' if o=='!' else r
    # ---- effects
    def body(g,b,c,ind):
        out=[];i=0;P=' '*ind;b=pdx.hoist(b)
        while i<len(b):
            k,o,v=b[i];i+=1
            if k in('if','else_if','else'):
                ch=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):ch.append((b[i][0],b[i][2]));i+=1
                w='if'
                for kk,vv in ch:
                    lim=[z for y,_,z in vv if y=='limit'];B=[z for z in vv if z[0]!='limit']
                    if lim:out.append(f'{P}{w} {g.cond(lim[0],c)}:');out+=g.body(B,c,ind+1) or [P+' pass'];w='elif'
                    else:
                        if w=='if':out+=g.body(B,c,ind)
                        else:out.append(P+'else:');out+=g.body(B,c,ind+1) or [P+' pass']
                        break
                continue
            out+=g.e1(k,o,v,c,ind)
        return out
    SETS=re.compile(r'^(set|add_to|subtract_from|multiply|divide|modulo)_(temp_)?variable$')
    def e1(g,k,o,v,c,ind):
        L=g.L;P=' '*ind
        if k is None or k in L.skip:return []
        m=g.SETS.match(k)
        if m and isinstance(v,list):
            op,t=m[1],m[2];d={a:z for a,_,z in v}
            if 'var' in d and 'value' in d and len(v)>=2:n,e=d['var'],d['value']
            else:n,_,e=[z for z in v if z[0]!='tooltip'][0]
            tgt=None
            if t and '^' not in n:tgt=f"T['{n}']";rd=None if op=='set' else g.ex(n,c)[0]
            elif not t:
                q=n[4:] if n.startswith('var:') else n
                if PLAIN.match(q) and q not in L.engset:tgt=f"v['{q}']";rd=f"vg('{q}',0.0)"
                elif q[:7].lower()=='global.' and PLAIN.match(q[7:]):tgt=f"Gv['{q[7:]}']";rd=f"Gg('{q[7:]}',0.0)"
            if tgt:
                e,q=g.ex(e,c)
                if op=='set':
                    if q is not None:return [f'{P}{tgt}={g.num(RR(q))[0]}']
                    r=e
                elif op=='add_to':r=f'{rd}+{e}'
                elif op=='subtract_from':r=f'{rd}-{e}'
                elif op=='multiply':r=f'{rd}*{e}'
                elif op=='divide':z=g.tn();r=f'({rd}/{z} if ({z}:={e}) else 0.0)'
                else:z=g.tn();r=f'(fmod({rd},{z}) if ({z}:={e}) else 0.0)'
                return [f'{P}x={r}',f'{P}{tgt}=round(x,5) if x.__class__ is float else RR(x)']
        if k in L.E and not m:
            if v=='no':return []
            return [f"{P}(cE.get('{k}') or fx('{k}'))(f)"]
        if k=='hidden_effect' and isinstance(v,list) and k not in L.effects:return g.body(v,c,ind)
        h=L.eff1(k,o,v,c)
        return [f'{P}{g.K(h)}(f)'] if h else []
    def make(g,src):
        q=CODE.get(src)
        if q is None:q=CODE[src]=compile(src,'<script>','exec')
        L=g.L;ns={'T':L.tmp,'Tg':L.tmp.get,'L':L,'Gv':L.G.v,'Gg':L.G.v.get,'DZ':L._dz,'RR':RR,'NUM':NUM,'EQ':EQ,'fmod':math.fmod,'floor':math.floor,'cE':L.cE,'fx':L.fx,'COLL':L._coll}
        for i,o in enumerate(g.k):ns[f'k{i}']=o
        exec(q,ns);return ns['F']
HEAD='def F(f):\n s=f.s;v=s.v;vg=v.get\n'
def _coll(L,name,fn,r,f):
    for s in L.collection(name,f):r=fn(Fr(s,f),r)
    return r
def _dz(L):L.unk['div0']+=1;return 0.0
def scopeword(L,x):return bool(re.fullmatch(r'THIS|PREV|ROOT|FROM|OWNER|CONTROLLER|[A-Z][A-Z0-9]{2}',x))
def eff(L,b,c):
    g=Gen(L)
    try:B=g.body(b,c,1)
    except Back:return O_eff(L,b,c)
    return g.make(HEAD+('\n'.join(B) or ' pass')+'\n')
def trig(L,b,c):
    g=Gen(L)
    try:x=g.cond(b,c)
    except Back:return O_trig(L,b,c)
    return g.make(HEAD+f' return {x}\n')
def maths(L,b,c):
    g=Gen(L)
    try:x=g.math(b,c)
    except Back:return O_maths(L,b,c)
    return g.make(HEAD+f' return {x}\n')
def on():Lang.eff,Lang.trig,Lang.maths,Lang._dz,Lang._coll,Lang.scopeword=eff,trig,maths,_dz,_coll,scopeword
def off():Lang.eff,Lang.trig,Lang.maths=O_eff,O_trig,O_maths
on()
