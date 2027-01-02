# Runs Millennium Dawn's own scripts outside the game: parser + compiler for the HOI4 script language.
import re,glob,os,collections,random,math
def toks(t):
    # a # inside quotes is text, not a comment
    return [x for x in re.findall(r'"[^"]*"|#[^\n]*|[{}]|[<>=!]=?|[^\s{}=<>"#]+',t) if x[0]!='#']
def parse(t):
    t=toks(t);i=0;n=len(t);root=[];st=[root]
    while i<n:
        k=t[i];i+=1
        if k=='}':
            if len(st)>1:st.pop()
            continue
        if i<n and t[i][0] in '=<>!' and k!='{':
            op=t[i];i+=1
            if i>=n:break
            if t[i]=='{':
                i+=1;b=[];st[-1].append((k,op,b));st.append(b)
            elif t[i] in('rgb','HSV','hsv') and i+1<n and t[i+1]=='{':
                i+=2;b=[];st[-1].append((k,op,b));st.append(b)
            else:st[-1].append((k,op,t[i].strip('"')));i+=1
        elif k=='{':
            b=[];st[-1].append((None,None,b));st.append(b)
        else:st[-1].append((k.strip('"'),None,None))
    return root
OLDELSE=bool(__import__('os').environ.get('OLDELSE'))   # only to compare with games simulated before this was corrected
def hoist(b):
    """old spelling: if = { limit A  X  else = { Y } } means the same as if = { limit A  X }  else = { Y }"""
    if OLDELSE:return b
    out=None
    for i,(k,o,v) in enumerate(b):
        if k in('if','else_if') and isinstance(v,list):
            keep=[];tail=[];last=None;lt=False
            for it in v:
                if it[0] in('else','else_if') and (lt or last not in('if','else_if')):tail.append(it);lt=True
                else:keep.append(it);lt=False
                last=it[0]
            if tail:
                if out is None:out=list(b[:i])
                out.append((k,o,keep));out+=tail;continue
        if out is not None:out.append((k,o,v))
    return b if out is None else out
def isnum(x):
    try:float(x);return True
    except (ValueError,TypeError):return False
class Tok(str):pass
PARSED={}
class Scope:
    __slots__=('kind','id','v','arr','flags','name','tag','ex','__weakref__')
    def __init__(s,kind,id,name=''):s.kind=kind;s.id=id;s.v={};s.arr={};s.flags={};s.name=name;s.tag=name;s.ex={}
    def __repr__(s):return f'<{s.kind}{s.id} {s.name}>'
class Fr:
    __slots__=('s','p')
    def __init__(f,s,p=None):f.s=s;f.p=p
class Stop(Exception):pass
MATH=('value','add','subtract','multiply','divide','max','min','modulo','mod','clamp','round','if','else_if','else','every_collection','named_collection','tooltip','input')
class Lang:
    def __init__(L,root):
        L.root=root;L.E={};L.T={};L.src={};L.cE={};L.cT={};L.tmp={};L.G=Scope('g',0,'global');L.day=0
        L.unk=collections.Counter();L.unkT=collections.Counter();L.logs=[];L.rng=random.Random(1);L.calls=collections.Counter()
        L.effects={};L.triggers={};L.engvar={};L.atvar={};L.ids={};L.tags={};L.main=None;L.consts={};L.strict=False;L.skip=set();L.hooks={}
        for d,D in(('scripted_effects',L.E),('scripted_triggers',L.T)):
            for f in sorted(glob.glob(root+'/common/'+d+'/*.txt')):L.loadfile(f,D)
        L.install()
    def loadfile(L,f,D):
        c={}
        # parsed files are kept: a parent process that read them once hands them to all games it starts
        i=(f,os.path.getmtime(f));q=PARSED.get(i)
        if q is None:q=PARSED[i]=parse(open(f,encoding='utf-8-sig',errors='replace').read())
        for k,o,v in q:
            if k and k[0]=='@':c[k]=v
            elif isinstance(v,list):D[k]=(v,c);L.src[k]=os.path.basename(f)
    # ---------- values
    def scopeof(L,name):
        """returns function fr->Scope for a scope keyword"""
        if name=='THIS':return lambda f:f.s
        if name=='PREV':return lambda f:(f.p or f).s
        if name=='PREV.PREV':return lambda f:((f.p or f).p or f).s
        if name=='ROOT':return lambda f:L.root_scope
        if name=='FROM':return lambda f:L.from_scope
        if name in('OWNER','owner','CONTROLLER','controller'):return lambda f:f.s.ex.get('owner',L.main)
        if name in('capital_scope','CAPITAL','capital'):return lambda f:f.s.ex.get('capital')
        if name in('overlord','OVERLORD'):return lambda f:L.tags.get(f.s.ex.get('overlord')) if f.s is not None else None
        if name=='faction_leader':return lambda f:None
        if name.startswith('var:') or name.startswith('event_target:') or name.startswith('global_event_target:'):
            if not name.startswith('var:'):return lambda f:None
            g=L.val(name[4:]);
            def h(f):
                x=g(f)
                return x if isinstance(x,Scope) else L.ids.get(x) if x else None
            return h
        if name.isdigit():
            return lambda f:L.ids.get(-int(name))
        if re.fullmatch(r'[A-Z][A-Z0-9]{2}',name):return lambda f:L.tags.get(name)
        return None
    def val(L,x,c={}):
        """compile a value token or maths block -> fn(fr)"""
        if isinstance(x,list):return L.maths(x,c)
        if x is None:return lambda f:0.0
        if x[0]=='@' and x in c:
            y=c[x];
            if isinstance(y,str) and isnum(y):y=float(y);return lambda f:y
            return L.val(y,c)
        if isnum(x):y=float(x);return lambda f:y
        x0=x
        x=x.split('?')[0]
        if x.startswith('var:') :return L.val(x[4:],c)
        if x.startswith('token:') or x.startswith('constant:'):y=Tok(x.split(':',1)[1]);return lambda f:y
        if x in('yes','no'):y=1.0 if x=='yes' else 0.0;return lambda f:y
        # global
        if x[:7].lower()=='global.':
            return L.var(x[7:],lambda f:L.G,c,notemp=True)
        m=re.match(r'^((?:(?:THIS|PREV|ROOT|FROM|OWNER|CONTROLLER|CAPITAL|owner|controller|capital_scope|overlord|OVERLORD|faction_leader|[A-Z][A-Z0-9]{2}|\d+)\.)+)(.+)$',x)
        if m and not isnum(x):
            parts=m[1][:-1].split('.')
            sc=None
            if parts==['PREV','PREV']:sc=L.scopeof('PREV.PREV')
            else:sc=L.scopeof(parts[-1])
            if sc:return L.var(m[2],sc,c,notemp=True)
        s=L.scopeof(x) if re.fullmatch(r'THIS|PREV|ROOT|FROM|OWNER|CONTROLLER|[A-Z][A-Z0-9]{2}',x) else None
        if s:return s
        return L.var(x,lambda f:f.s,c)
    def var(L,x,sc,c,notemp=False):
        tmp=L.tmp
        if x=='id':
            def g(f):
                s=sc(f);return s.id if s else 0
            return g
        if '@' in x and not x.startswith('@'):
            a,b=x.split('@',1)
            if a in L.atvar:
                h=L.atvar[a]
                if '^' in b:b=b.split('^')[0]
                return lambda f:h(sc(f),b,f)
            # variable with scope suffix e.g. foo@ROOT
            m=re.match(r'^(ROOT|PREV|THIS|FROM|[A-Z]{3})$',b)
            if m:
                q=L.scopeof(b)
                def g(f):
                    s=sc(f);t=q(f);return s.v.get(a+'@'+str(t.id if t else 0),0.0) if s else 0.0
                return g
            L.unk['@'+a]+=1;return lambda f:0.0
        if '^' in x:
            a,b=x.split('^',1)
            if '^' in b or ':' in b:b=b.split('^')[0]
            if b=='num':
                def g(f):
                    if not notemp and a in tmp and isinstance(tmp[a],list):return float(len(tmp[a]))
                    s=sc(f);return float(len(s.arr.get(a,()))) if s else 0.0
                return g
            i=L.val(b,c)
            def g(f):
                A=tmp.get(a) if not notemp else None
                if not isinstance(A,list):
                    s=sc(f);A=s.arr.get(a) if s else None
                if not A:return 0.0
                k=i(f);k=int(k) if not isinstance(k,Scope) else -1
                return A[k] if -len(A)<=k<len(A) else 0.0
            return g
        if x in L.engvar:
            h=L.engvar[x]
            return lambda f:h(sc(f),f)
        if notemp:
            def g(f):
                s=sc(f);return s.v.get(x,0.0) if s else 0.0
            return g
        def g(f):
            y=tmp.get(x)
            if y is not None:return y
            return f.s.v.get(x,0.0)
        return g
    def maths(L,b,c):
        ops=[]
        i=0
        while i<len(b):
            k,o,v=b[i];i+=1
            if k=='tooltip':continue
            if k in('if',):
                ch=[(v,)];
                chain=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):chain.append((b[i][0],b[i][2]));i+=1
                cc=[]
                for kk,vv in chain:
                    lim=[z for y,_,z in vv if y=='limit'];cond=L.mcond(lim[0],c) if lim else None
                    cc.append((cond,L.mathops([z for z in vv if z[0]!='limit'],c)))
                ops.append(('if',cc));continue
            if k=='every_collection':
                name=[z for y,_,z in v if y in('named_collection','input')];lim=[z for y,_,z in v if y=='limit']
                rest=[z for z in v if z[0] not in('named_collection','input','limit')]
                ops.append(('coll',name[0] if name else '',L.mcond(lim[0],c) if lim else None,L.mathops(rest,c)));continue
            ops+=L.mathops([b[i-1]],c)
        run=L.runops
        return lambda f:run(ops,0.0,f)
    def mathops(L,b,c):
        ops=[];i=0
        while i<len(b):
            k,o,v=b[i];i+=1
            if k=='tooltip':continue
            if k in('value','add','subtract','multiply','divide','max','min','modulo','mod'):ops.append((k,L.val(v,c)))
            elif k=='round':ops.append(('round',None))
            elif k in('greater_than','less_than','equals','not_equals','greater_than_or_equals','less_than_or_equals'):ops.append(('cmp',k,L.val(v,c)))
            elif k=='clamp':
                d={a:L.val(z,c) for a,_,z in v};ops.append(('clamp',d.get('min'),d.get('max')))
            elif k=='if':
                chain=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):chain.append((b[i][0],b[i][2]));i+=1
                cc=[]
                for kk,vv in chain:
                    lim=[z for y,_,z in vv if y=='limit'];cc.append((L.mcond(lim[0],c) if lim else None,L.mathops([z for z in vv if z[0]!='limit'],c)))
                ops.append(('if',cc))
            elif k=='every_collection':
                name=[z for y,_,z in v if y in('named_collection','input')];lim=[z for y,_,z in v if y=='limit']
                rest=[z for z in v if z[0] not in('named_collection','input','limit')]
                ops.append(('coll',name[0] if name else '',L.mcond(lim[0],c) if lim else None,L.mathops(rest,c)))
            elif k=='lerp':
                d={a:L.val(z,c) for a,_,z in v};ops.append(('lerp',d['to'],d['alpha']))
            else:raise Exception(f'maths {k} in {str(b)[:300]}')
        return ops
    CMP={'less_than':lambda a,b:a<b,'greater_than':lambda a,b:a>b,'less_than_or_equals':lambda a,b:a<=b,'greater_than_or_equals':lambda a,b:a>=b,'equals':lambda a,b:abs(a-b)<1e-9,'not_equals':lambda a,b:abs(a-b)>=1e-9}
    def mcond(L,lim,c):
        """{ value = x add = y greater_than = z and = {...} }   conditions inside formulas and in check_expr"""
        if not any(k=='value' for k,_,_ in lim) and not any(k.lower() in('and','or','not') and isinstance(z,list) and any(q[0]=='value' for q in z) for k,_,z in lim):return L.trig(lim,c)
        parts=[];num=[]
        for k,o,z in lim:
            if k in L.CMP:
                v=L.maths([q for q in num],c) if num else (lambda f:0.0);parts.append((lambda f,v=v,q=L.CMP[k],g=L.val(z,c):q(v(f),g(f))))
            elif k.lower()=='and':parts.append(L.mcond(z,c))
            elif k.lower()=='or':
                t=[L.mcond([q],c) for q in z] if not any(q[0]=='value' for q in z) else [L.mcond(z,c)];parts.append(lambda f,t=t:any(x(f) for x in t))
            elif k.lower()=='not':parts.append(lambda f,t=L.mcond(z,c):not t(f))
            elif k=='value' or k in('add','subtract','multiply','divide','max','min','clamp','round','modulo','mod','if','else_if','else','every_collection','lerp'):num.append((k,o,z))
            elif k!='tooltip':parts.append(L.trig([(k,o,z)],c))
        if num and not any(k in L.CMP for k,_,_ in lim):
            v=L.maths(num,c);parts.append(lambda f:v(f)!=0)
        return lambda f:all(p(f) for p in parts)
    def runops(L,ops,r,f):
        for op in ops:
            k=op[0]
            if k=='value':r=op[1](f)
            elif k=='add':r+=op[1](f)
            elif k=='subtract':r-=op[1](f)
            elif k=='multiply':r*=op[1](f)
            elif k=='divide':
                d=op[1](f);
                if d==0:L.unk['div0']+=1;r=0.0
                else:r/=d
            elif k=='max':r=max(r,op[1](f))
            elif k=='min':r=min(r,op[1](f))
            elif k in('mod','modulo'):
                d=op[1](f);r=math.fmod(r,d) if d else 0.0
            elif k=='clamp':
                if op[1]:r=max(r,op[1](f))
                if op[2]:r=min(r,op[2](f))
            elif k=='round':r=float(math.floor(r+.5))
            elif k=='lerp':r+=(op[1](f)-r)*op[2](f)
            elif k=='cmp':
                y=op[2](f);r=1.0 if {'greater_than':r>y,'less_than':r<y,'equals':abs(r-y)<1e-9,'not_equals':abs(r-y)>=1e-9,'greater_than_or_equals':r>=y,'less_than_or_equals':r<=y}[op[1]] else 0.0
            elif k=='if':
                for cond,o2 in op[1]:
                    if cond is None or cond(f):r=L.runops(o2,r,f);break
            elif k=='coll':
                for s in L.collection(op[1],f):
                    g=Fr(s,f)
                    if op[2] is None or op[2](g):r=L.runops(op[3],r,g)
        return r
    def collection(L,name,f):
        if name=='controlled_states_collection':return f.s.ex.get('states',())
        L.unk['collection '+name]+=1;return ()
    # ---------- triggers
    def trig(L,b,c):
        fs=[];i=0;b=hoist(b)
        while i<len(b):
            k,o,v=b[i];i+=1
            if k in('if','else_if','else'):
                chain=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):chain.append((b[i][0],b[i][2]));i+=1
                cc=[]
                for kk,vv in chain:
                    lim=[z for y,_,z in vv if y=='limit'];cc.append((L.trig(lim[0],c) if lim else None,L.trig([z for z in vv if z[0]!='limit'],c)))
                def h(f,cc=cc):
                    for a,b2 in cc:
                        if a is None or a(f):return b2(f)
                    return True
                fs.append(h);continue
            fs.append(L.trig1(k,o,v,c))
        fs=tuple(x for x in fs if x)
        if len(fs)==1:return fs[0]
        def g(f):
            for x in fs:
                if not x(f):return False
            return True
        return g
    def trig1(L,k,o,v,c):
        if k in('tooltip','hidden_trigger') and k=='tooltip':return None
        if k in('AND','hidden_trigger','custom_trigger_tooltip','custom_override_tooltip'):
            return L.trig([z for z in v if z[0]!='tooltip'],c)
        if k=='NOT':
            t=[L.trig1(*z,c) for z in v];t=[x for x in t if x];return lambda f:not any(x(f) for x in t)
        if k=='OR':
            t=[L.trig1(*z,c) for z in v];t=[x for x in t if x];return lambda f:any(x(f) for x in t)
        if k=='count_triggers':
            am=[(oo,float(z)) for y,oo,z in v if y=='amount'][0][1];t=[L.trig1(*z,c) for z in v if z[0]!='amount'];return lambda f:sum(1 for x in t if x(f))>=am
        if k=='always':y=v=='yes';return lambda f:y
        if k in('if','else_if','else') and isinstance(v,list):return L.trig([('if',o,v)],c)
        if k.endswith('_temp_variable') or k=='set_temp_variable_to_random' or (k.startswith('find_') and k.endswith('_in_array')):
            h=L.eff1(k,o,v,c)              # variables worked out inside a condition: always true
            if h is None:return None
            def g(f):h(f);return True
            return g
        if k=='check_variable':return L.chk(v,c)
        if k in L.T:
            want=v!='no'
            def g(f):
                t=L.cT.get(k)
                if t is None:
                    L.cT[k]=lambda f:False;t=L.cT[k]=L.trig(L.T[k][0],{**L.consts,**L.T[k][1]})
                return bool(t(f))==want
            return g
        if k in L.triggers:
            h=L.triggers[k](o,v,c)
            return h
        if k=='check_expr':return L.mcond(v,c)
        if k in('any_of','all_of'):
            d={y:z for y,_,z in v if y in('array','value','index')};ar=L.arrref(d['array'],c);vn=d.get('value','v');ix=d.get('index','i');t=L.trig([z for z in v if z[0] not in('array','value','index','tooltip')],c);every=k=='all_of';tmp=L.tmp
            def g(f):
                for i,x in enumerate(list(ar(f))):
                    tmp[vn]=x;tmp[ix]=float(i)
                    if bool(t(f))!=every:return not every
                return every
            return g
        if k=='any_country_with_original_tag':
            q=[z for y,_,z in v if y=='original_tag_to_check'];t=L.trig([z for z in v if z[0] not in('original_tag_to_check','tooltip')],c)
            return lambda f:any(t(Fr(x,f)) for x in L.countries if q and x.ex.get('origtag')==q[0])
        m=re.match(r'^(any|all)_(.+)$',k)
        if m and isinstance(v,list):
            lst=L.lister(m[2],v,c)
            if lst:
                t=L.trig([z for z in v if z[0] not in('array','tooltip','count')],c);cnt=[float(z) for y,_,z in v if y=='count'];
                if m[1]=='any':
                    if cnt:return lambda f:sum(1 for s in lst(f) if t(Fr(s,f)))>=cnt[0]
                    return lambda f:any(t(Fr(s,f)) for s in lst(f))
                return lambda f:all(t(Fr(s,f)) for s in lst(f))
        sc=L.scopeof(k)
        if sc and isinstance(v,list):
            t=L.trig(v,c)
            def g(f):
                s=sc(f);return bool(s) and t(Fr(s,f))
            return g
        L.unkT[k]+=1
        if L.strict:raise Exception('unknown trigger '+str(k))
        return lambda f:False
    def chk(L,v,c):
        CM={'less_than':'<','greater_than':'>','equals':'=','not_equals':'!','less_than_or_equals':'<=','greater_than_or_equals':'>='}
        d={a:z for a,_,z in v}
        if ('var' in d and 'value' in d) or 'compare' in d:
            if 'var' not in d or 'value' not in d:   # { name = value compare = ... }
                q=[z for z in v if z[0] not in('compare','tooltip')][0];d={**d,'var':q[0],'value':q[2]}
            a=L.val(d['var'],c);b=L.val(d['value'],c);o=CM[d.get('compare','equals')]
        elif len(v)==1:
            if v[0][1] is None:a=L.val(v[0][0],c);b=lambda f:0.0;o='!'
            else:a=L.val(v[0][0],c);b=L.val(v[0][2],c);o=v[0][1]
        else:
            t=[L.chk([z],c) for z in v if z[0]!='tooltip'];return lambda f:all(x(f) for x in t)
        def num(x):return x.id if isinstance(x,Scope) else 0.0 if x is None else x
        if o=='<':return lambda f:num(a(f))<num(b(f))-1e-9
        if o=='>':return lambda f:num(a(f))>num(b(f))+1e-9
        if o=='<=':return lambda f:num(a(f))<=num(b(f))
        if o=='>=':return lambda f:num(a(f))>=num(b(f))
        def eq(f):
            x,y=num(a(f)),num(b(f))
            if isinstance(x,str) or isinstance(y,str):return x==y
            return abs(x-y)<1e-6
        if o=='!':return lambda f:not eq(f)
        return eq
    def lister(L,n,v,c):
        """scope lists used by every_/random_/any_/all_"""
        if n in('controlled_state','owned_state','core_state','owned_controlled_state','state'):return lambda f:list(f.s.ex.get('states',())) if f.s.kind=='c' else list(L.main.ex['states'])
        if n in('country','other_country','country_with_original_tag','possible_country'):
            return lambda f:[x for x in L.countries if n!='other_country' or x is not f.s]
        if n in('neighbor_country','neighbor_state','subject_country','allied_country','enemy_country','occupied_country','faction_member','country_of','guaranteed_country','unit_leader','army_leader','navy_leader','character','active_scientist','scientist','military_industrial_organization','operative','collection_element','country_division','state_division'):
            if n=='neighbor_country':return lambda f:list(f.s.ex.get('neighbors',()))
            if n=='collection_element':return lambda f:[]
            return lambda f:[]
        if n in('of_scopes','scope_in_array','of'):
            a=[z for y,_,z in v if y=='array']
            if not a:return lambda f:[]
            g=L.arrref(a[0],c)
            return lambda f:[s for s in (x if isinstance(x,Scope) else L.ids.get(x) for x in list(g(f))) if s]
        return None
    def arrref(L,name,c):
        tmp=L.tmp
        if name[:7].lower()=='global.':n=name[7:];return lambda f:L.G.arr.setdefault(n,[])
        m=re.match(r'^(THIS|PREV|ROOT|FROM|[A-Z][A-Z0-9]{2}|OWNER)\.(.+)$',name)
        if m:
            sc=L.scopeof(m[1]);n=m[2];return lambda f:sc(f).arr.setdefault(n,[]) if sc(f) else []
        def g(f):
            if isinstance(tmp.get(name),list):return tmp[name]
            return f.s.arr.setdefault(name,[])
        return g
    # ---------- effects
    def eff(L,b,c):
        fs=[];i=0;b=hoist(b)
        while i<len(b):
            k,o,v=b[i];i+=1
            if k in('if','else_if','else'):
                chain=[(k,v)]
                while i<len(b) and b[i][0] in('else_if','else'):chain.append((b[i][0],b[i][2]));i+=1
                cc=[]
                for kk,vv in chain:
                    lim=[z for y,_,z in vv if y=='limit'];cc.append((L.trig(lim[0],c) if lim else None,L.eff([z for z in vv if z[0]!='limit'],c)))
                def h(f,cc=cc):
                    for a,b2 in cc:
                        if a is None or a(f):b2(f);return
                fs.append(h);continue
            h=L.eff1(k,o,v,c)
            if h:fs.append(h)
        fs=tuple(fs)
        if len(fs)==1:return fs[0]
        def g(f):
            for x in fs:x(f)
        return g
    def run(L,name,s,root=None):
        L.root_scope=root or s;L.from_scope=None
        L.fx(name)(Fr(s))
    def fx(L,k):
        t=L.cE.get(k)
        if t is None:
            box=[None]
            L.cE[k]=lambda f:box[0](f)
            body=L.eff(L.E[k][0],{**L.consts,**L.E[k][1]});box[0]=body
            if k in L.hooks:
                hk=L.hooks[k];t=lambda f:hk(f,body)
            else:t=body
            L.cE[k]=t
        return t
    def setter(L,name,c):
        """returns fn(fr)->(dict,key) or array writer for an assignable variable"""
        tmp=L.tmp
        def mk(sc,n):
            if '^' in n:
                a,i=n.split('^',1);gi=L.val(i,c)
                def w(f,val,op):
                    s=sc(f);
                    if s is None:return
                    A=s.arr.setdefault(a,[]);k=gi(f);k=int(k)
                    if k<0:k+=len(A)
                    if k<0:
                        if i!='-1' and i!='num':return
                        A.append(0.0);k=0
                    while len(A)<=k:A.append(0.0)
                    A[k]=op(A[k],val)
                return w
            if '@' in n:
                a,b=n.split('@',1);q=L.scopeof(b)
                def w(f,val,op):
                    s=sc(f);t=q(f) if q else None
                    if s is None:return
                    n2=a+'@'+str(t.id if t else b);s.v[n2]=op(s.v.get(n2,0.0),val)
                return w
            def w(f,val,op):
                s=sc(f)
                if s is None:return
                if n in L.engset and s.kind!='g':L.engset[n](s,op(L.engvar[n](s,f) if n in L.engvar else 0.0,val));return
                s.v[n]=op(s.v.get(n,0.0),val)
            return w
        if name.startswith('var:'):name=name[4:]
        if name[:7].lower()=='global.':return mk(lambda f:L.G,name[7:])
        m=re.match(r'^((?:(?:THIS|PREV|ROOT|FROM|OWNER|CONTROLLER|[A-Z][A-Z0-9]{2}|\d+)\.)+)(.+)$',name)
        if m:
            p=m[1][:-1].split('.');return mk(L.scopeof('PREV.PREV') if p==['PREV','PREV'] else L.scopeof(p[-1]),m[2])
        m=re.match(r'^var:([^.]+)\.(.+)$',name)
        return mk(lambda f:f.s,name)
    engset={}
    def eff1(L,k,o,v,c):
        if k is None:return None
        if k in L.skip:return None
        m=re.match(r'^(set|add_to|subtract_from|multiply|divide|modulo|round|clamp)_(temp_)?variable$',k)
        tmp=L.tmp
        if m:
            op,t=m[1],m[2]
            if op in('round',):
                n=v if isinstance(v,str) else [z for y,_,z in v if y=='var'][0]
                g=L.val(n,c)
                if t:
                    def h(f):tmp[n]=float(math.floor(g(f)+.5))
                    return h
                w=L.setter(n,c);return lambda f:w(f,float(math.floor(g(f)+.5)),lambda a,b:b)
            d={a:z for a,_,z in v}
            if op=='clamp':
                n=d['var'];g=L.val(n,c);lo=L.val(d['min'],c) if 'min' in d else None;hi=L.val(d['max'],c) if 'max' in d else None
                def cl(f):
                    x=g(f);x=0.0 if x is None else x
                    if lo:x=max(x,lo(f) or 0.0)
                    if hi:x=min(x,hi(f) or 0.0)
                    return x
                if t and '^' not in n:
                    def h(f):tmp[n]=cl(f)
                    return h
                w=L.setter(n,c);return lambda f:w(f,cl(f),lambda a,b:b)
            if 'var' in d and 'value' in d and len(v)>=2:n,e=d['var'],d['value']
            else:n,_,e=[z for z in v if z[0]!='tooltip'][0]
            g=L.val(e,c)
            OPF={'set':lambda a,b:b,'add_to':lambda a,b:a+b,'subtract_from':lambda a,b:a-b,'multiply':lambda a,b:a*b,'divide':lambda a,b:(a/b if b else 0.0),'modulo':lambda a,b:math.fmod(a,b) if b else 0.0}[op]
            R=lambda x:round(x,5) if isinstance(x,float) else (round(float(x),5) if isinstance(x,int) else x)
            if t and '^' not in n:
                rd=L.val(n,c)
                if op=='set':
                    def h(f):tmp[n]=R(g(f))
                else:
                    def h(f):tmp[n]=R(OPF(rd(f),g(f)))
                return h
            if t:
                a,i=n.split('^',1);gi=L.val(i,c)
                def h(f):
                    A=tmp.setdefault(a,[]);kx=int(gi(f))
                    while len(A)<=kx:A.append(0.0)
                    A[kx]=R(OPF(A[kx],g(f)))
                return h
            w=L.setter(n,c)
            return lambda f:w(f,g(f),lambda a,b:R(OPF(a,b)))
        if k in('clear_variable',):
            n=v if isinstance(v,str) else None
            w=L.setter(n,c)
            def h(f):
                if '^' in n or '.' in n or '@' in n:w(f,0.0,lambda a,b:0.0)
                else:f.s.v.pop(n,None)
            return h
        if k in L.E:
            if v=='no':return None
            def g(f):
                t=L.cE.get(k)
                if t is None:t=L.fx(k)
                t(f)
            return g
        if k in L.effects:return L.effects[k](o,v,c)
        if k in('hidden_effect','effect_tooltip','custom_effect_tooltip','custom_override_tooltip','tooltip','show_unit_leaders_tooltip'):
            return L.eff(v,c) if k=='hidden_effect' else None
        m=re.match(r'^(every|random)_(.+)$',k)
        if m and isinstance(v,list):
            lst=L.lister(m[2],v,c)
            if lst:
                lim=[z for y,_,z in v if y=='limit'];t=L.trig(lim[0],c) if lim else None
                body=L.eff([z for z in v if z[0] not in('limit','array','display_individual_scopes','random_select_amount','tooltip','prioritize')],c);ev=m[1]=='every'
                am=[z for y,_,z in v if y=='random_select_amount'];am=L.val(am[0],c) if am and isinstance(am[0],str) and not os.environ.get('OLDSEL') else None
                pr={int(float(x)) for y,_,z in v if y=='prioritize' and isinstance(z,list) for q in z for x in (q if isinstance(q,tuple) else (q,)) if isinstance(x,str) and x.lstrip('-').isdigit()}
                def h(f):
                    ss=lst(f)
                    if t:ss=[s for s in ss if t(Fr(s,f))]
                    if not ev:
                        if not ss:return
                        if pr:ss=[s for s in ss if abs(getattr(s,'id',0) or 0) in pr] or ss
                        ss=[L.rng.choice(ss)]
                    elif am is not None:
                        n=max(0,int(am(f)))
                        if len(ss)>n:ss=L.rng.sample(ss,n)      # random_select_amount: only that many, drawn at random
                    for s in ss:body(Fr(s,f))
                return h
        if isinstance(v,list):
            sc=L.scopeof(k)
            if sc:
                body=L.eff(v,c)
                def h(f):
                    s=sc(f)
                    if s:body(Fr(s,f))
                return h
        L.unk[k]+=1
        if L.strict:raise Exception('unknown effect '+str(k))
        return None
    # ---------- built-in language features
    def install(L):
        ef,tr=L.effects,L.triggers
        def reg(d,*n):
            def z(fn):
                for x in n:d[x]=fn
                return fn
            return z
        @reg(ef,'log')
        def _(o,v,c):
            txt=v if isinstance(v,str) else ''
            if 'AUTO ECONOMY' not in txt and 'MDREC' not in txt and 'MDAEREC' not in txt:return None
            t=re.sub(r'^.*?\]: ','',txt)
            parts=re.split(r'(\[[^\]]*\])',t);out=[]
            for p in parts:
                m=re.match(r'\[\?([^|\]]+)(?:\|([^\]]*))?\]',p)
                if m and txt.startswith('MDAEREC'):   # written like the game does it, with the number of decimals that is asked for
                    g,n=L.val(m[1],c),int(m[2] or 2);out.append(lambda f,g=g,n=n:f'{float(g(f) or 0):.{n}f}')
                elif m:out.append(L.val(m[1],c))
                elif p.startswith('['):
                    n=p[1:-1].split('.')[0];out.append(L.scopeof(n) if n in('THIS','ROOT','PREV') else (lambda f:''))
                else:out.append(p)
            def h(f):
                s=''
                for p in out:
                    if isinstance(p,str):s+=p
                    else:
                        x=p(f);s+=(x.name if isinstance(x,Scope) else f'{x:.4f}' if isinstance(x,float) and txt.startswith('MDREC') else f'{x:.3g}' if isinstance(x,float) else str(x))
                L.logs.append((L.day,s))
            return h
        @reg(ef,'while_loop_effect')
        def _(o,v,c):
            lim=[z for y,_,z in v if y=='limit'];t=L.trig(lim[0],c) if lim else None;body=L.eff([z for z in v if z[0]!='limit'],c)
            def h(f):
                n=0
                while (t is None or t(f)):
                    body(f);n+=1
                    if n>1000:raise Exception('endless loop')
            return h
        @reg(ef,'for_loop_effect')
        def _(o,v,c):
            d={a:z for a,_,z in v};nm=d.get('value','v');st=L.val(d.get('start','0'),c);en=L.val(d.get('end','0'),c);add=L.val(d.get('add','1'),c);cm=d.get('compare','less_than')
            body=L.eff([z for z in v if z[0] not in('value','start','end','add','compare','break','tooltip')],c);bk=d.get('break','break')
            def h(f):
                i=st(f);e=en(f);s=add(f);n=0;L.tmp.pop(bk,None)
                CM={'less_than':lambda a,b:a<b,'less_than_or_equals':lambda a,b:a<=b,'greater_than':lambda a,b:a>b,'greater_than_or_equals':lambda a,b:a>=b,'not_equals':lambda a,b:a!=b}[cm]
                while CM(i,e):
                    L.tmp[nm]=i;body(f);i+=s;n+=1
                    if L.tmp.get(bk):break
                    if n>1000:raise Exception('endless loop')
            return h
        @reg(ef,'for_each_loop')
        def _(o,v,c):
            d={a:z for a,_,z in v if isinstance(z,str)};a=L.arrref(d['array'],c);vn=d.get('value','v');ix=d.get('index','i')
            body=L.eff([z for z in v if z[0] not in('array','value','index','break')],c);bk=d.get('break','break')
            def h(f):
                L.tmp.pop(bk,None)
                for i,x in enumerate(list(a(f))):
                    L.tmp[vn]=x;L.tmp[ix]=float(i);body(f)
                    if L.tmp.get(bk):break
            return h
        @reg(ef,'for_each_scope_loop')
        def _(o,v,c):
            a=L.arrref([z for y,_,z in v if y=='array'][0],c);body=L.eff([z for z in v if z[0] not in('array','break','tooltip')],c)
            def h(f):
                for x in list(a(f)):
                    s=x if isinstance(x,Scope) else L.ids.get(x)
                    if s:body(Fr(s,f))
            return h
        def arrop(temp,kind):
            def z(o,v,c):
                d={a:zz for a,_,zz in v if a in('array','value','index')}
                if 'array' in d:n=d['array'];e=d.get('value');ix=d.get('index')
                else:n,_,e=v[0];ix=None
                g=L.val(e,c) if e is not None else (lambda f:f.s);gi=L.val(ix,c) if ix else None
                ref=(lambda f:L.tmp.setdefault(n,[]) if isinstance(L.tmp.get(n,[]),list) else L.tmp.__setitem__(n,[]) or L.tmp[n]) if temp else L.arrref(n,c)
                def h(f):
                    A=ref(f);x=g(f)
                    if kind=='add':
                        if gi:A.insert(int(gi(f)),x)
                        else:A.append(x)
                    else:
                        if gi:
                            i=int(gi(f))
                            if -len(A)<=i<len(A):A.pop(i)
                        else:
                            for i,y in enumerate(A):
                                if y is x or (not isinstance(y,Scope) and not isinstance(x,Scope) and y==x) or (isinstance(y,Scope) and y.id==x) or (isinstance(x,Scope) and x.id==y):A.pop(i);break
                return h
            return z
        ef['add_to_array']=arrop(0,'add');ef['remove_from_array']=arrop(0,'rem');ef['add_to_temp_array']=arrop(1,'add');ef['remove_from_temp_array']=arrop(1,'rem')
        @reg(ef,'clear_array')
        def _(o,v,c):
            a=L.arrref(v,c);return lambda f:a(f).clear()
        @reg(ef,'clear_temp_array')
        def _(o,v,c):return lambda f:L.tmp.__setitem__(v,[])
        def resize(temp):
            def z(o,v,c):
                d={a:zz for a,_,zz in v}
                if 'array' not in d:d={'array':v[0][0],'size':v[0][2],**{a:z for a,z in d.items() if a=='value'}}   # { name = size }
                n=d['array'];g=L.val(d.get('size','0'),c);e=L.val(d.get('value','0'),c)
                ref=(lambda f:L.tmp.setdefault(n,[])) if temp else L.arrref(n,c)
                def h(f):
                    A=ref(f);k=int(g(f))
                    while len(A)<k:A.append(e(f))
                    del A[k:]
                return h
            return z
        ef['resize_array']=resize(0);ef['resize_temp_array']=resize(1)
        def flagname(v):
            if '@' in v:
                a,b=v.split('@',1);q=L.scopeof(b)
                if b.startswith('var:') or q:
                    def g(f):
                        s=q(f);return a+'@'+str(s.id if s else 0)
                    return g
            return lambda f:v
        def setf(sc):
            def z(o,v,c):
                if isinstance(v,str):
                    n=flagname(v);return lambda f:(sc(f).flags.__setitem__(n(f),(1.0,1e9)) if sc(f) else None)
                d={a:zz for a,_,zz in v};n=flagname(d['flag']);dd=L.val(d.get('days','1e9'),c);vv=L.val(d.get('value','1'),c)
                return lambda f:sc(f).flags.__setitem__(n(f),(vv(f),L.day+dd(f)))
            return z
        def clrf(sc):
            def z(o,v,c):
                n=flagname(v);return lambda f:sc(f).flags.pop(n(f),None)
            return z
        def hasf(sc):
            def z(o,v,c):
                if isinstance(v,str):n=flagname(v);vv=None
                else:
                    d={a:(op,zz) for a,op,zz in v};n=flagname(d['flag'][1]);vv=(d['value'][0],L.val(d['value'][1],c)) if 'value' in d else None
                def h(f):
                    s=sc(f)
                    if s is None:return False
                    x=s.flags.get(n(f))
                    if x is None or x[1]<=L.day:return False
                    if vv:
                        b=vv[1](f);return x[0]>b if vv[0]=='>' else x[0]<b if vv[0]=='<' else x[0]==b
                    return True
                return h
            return z
        for n in('country','state','character'):
            ef[f'set_{n}_flag']=setf(lambda f:f.s);ef[f'clr_{n}_flag']=clrf(lambda f:f.s);tr[f'has_{n}_flag']=hasf(lambda f:f.s)
        ef['set_global_flag']=setf(lambda f:L.G);ef['clr_global_flag']=clrf(lambda f:L.G);tr['has_global_flag']=hasf(lambda f:L.G)
        @reg(tr,'has_variable')
        def _(o,v,c):
            if v[:7].lower()=='global.':n=v[7:];return lambda f:n in L.G.v
            if '^' in v:
                a,i=v.split('^');g=L.val(i,c);return lambda f:len(f.s.arr.get(a,()))>int(g(f))
            if '@' in v:
                g=L.val(v,c);return lambda f:g(f)!=0
            m=re.match(r'^(ROOT|PREV|THIS|FROM|[A-Z]{3})\.(.+)$',v)
            if m:
                q=L.scopeof(m[1]);return lambda f:bool(q(f)) and m[2] in q(f).v
            return lambda f:v in f.s.v or v in L.tmp or v in L.engvar
        @reg(tr,'is_in_array')
        def _(o,v,c):
            d={a:z for a,_,z in v}
            if 'array' in d:a=L.arrref(d['array'],c);g=L.val(d['value'],c) if 'value' in d else (lambda f:f.s)
            else:a=L.arrref(v[0][0],c);g=L.val(v[0][2],c)
            def h(f):
                x=g(f);xi=x.id if isinstance(x,Scope) else x
                return any((y.id if isinstance(y,Scope) else y)==xi for y in a(f))
            return h
        @reg(ef,'random_list')
        def _(o,v,c):
            ch=[]
            for k,_,b in v:
                if k in('log','seed'):continue
                w=L.val(k,c);mods=[]
                for a,_,z in b:
                    if a=='modifier':
                        fac=[y for x,_,y in z if x in('factor','add')];ad=[x for x,_,y in z if x in('factor','add')][0]
                        mods.append((ad,L.val(fac[0],c),L.trig([y for y in z if y[0] not in('factor','add')],c)))
                ch.append((w,mods,L.eff([z for z in b if z[0]!='modifier'],c)))
            def h(f):
                ws=[]
                for w,mods,_ in ch:
                    x=float(w(f))
                    for ad,g,t in mods:
                        if t(f):x=x*g(f) if ad=='factor' else x+g(f)
                    ws.append(max(0,x))
                t=sum(ws)
                if t<=0:return
                r=L.rng.random()*t
                for x,(_,_,e) in zip(ws,ch):
                    r-=x
                    if r<0:e(f);return
            return h
        @reg(ef,'random')
        def _(o,v,c):
            ch=[L.val(z,c) for y,_,z in v if y=='chance'][0];e=L.eff([z for z in v if z[0]!='chance'],c)
            return lambda f:e(f) if L.rng.random()*100<ch(f) else None
        def rnd(temp):
            def z(o,v,c):
                d={a:zz for a,_,zz in v};n=d['var'];lo=L.val(d.get('min','0'),c);hi=L.val(d.get('max','1'),c);integer=d.get('integer')=='yes';own=random.Random() if n=='MDAE_game' else None   # the number of the game is not part of the luck
                w=None if temp else L.setter(n,c)
                def h(f):
                    R=own or L.rng;a,b=lo(f),hi(f);x=float(int(a+R.random()*(b-a))) if integer else round(a+R.random()*(b-a),5)
                    if temp:L.tmp[n]=x
                    else:w(f,x,lambda p,q:q)
                return h
            return z
        ef['set_variable_to_random']=rnd(0);ef['set_temp_variable_to_random']=rnd(1)
        for n in('min','max'):
            pass
        def findx(high):
            def z(o,v,c):
                d={a:zz for a,_,zz in v};a=d['array'];ref=L.arrref(a,c);vn=d.get('value','value');ix=d.get('index','index')
                def h(f):
                    A=[x if isinstance(x,(int,float)) else 0.0 for x in ref(f)]
                    if not A:return
                    m=max(A) if high else min(A);L.tmp[vn]=m;L.tmp[ix]=float(A.index(m))
                return h
            return z
        ef['find_highest_in_array']=findx(True);ef['find_lowest_in_array']=findx(False)
        def rndz(o,v,c):
            if isinstance(v,str):return lambda f:L.tmp.__setitem__(v,L.rng.random())
            d={a:zz for a,_,zz in v};n=d['var'];lo=L.val(d.get('min','0'),c);hi=L.val(d.get('max','1'),c);lam=L.val(d.get('lambda','1'),c);dist=d.get('distribution','uniform')
            def h(f):
                if dist=='poisson':
                    k=0;p=1.0;e=math.exp(-lam(f))
                    while True:
                        p*=L.rng.random()
                        if p<=e:break
                        k+=1
                    x=max(float(k),lo(f))
                else:x=lo(f)+L.rng.random()*(hi(f)-lo(f))
                L.tmp[n]=x
            return h
        ef['randomize_temp_variable']=rndz
