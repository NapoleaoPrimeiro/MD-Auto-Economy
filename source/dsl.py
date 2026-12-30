"""Small indentation language -> HOI4 script. Keeps the mod source short and makes sign/bracket mistakes hard.
 t.x := expr      set_temp_variable mdt_x      v.x := expr   set_variable MDAE_x      NAME := expr  set_variable NAME
 +=  -=  *=       add/subtract/multiply
 if A & !B & any(C | D):   /  elif ...:  /  else:
 every state / every country / scope blocks: 'every_owned_state: cond & cond'  or raw 'xyz = {' lines pass through
"""
import ast,re
OPS={ast.Add:'add',ast.Sub:'subtract',ast.Mult:'multiply',ast.Div:'divide'}
def num(x):
    x=float(x);s=f'{x:.5f}'.rstrip('0').rstrip('.');return s if s not in('-0','') else '0'
def atom(n):
    if isinstance(n,ast.Constant):return num(n.value)
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub) and isinstance(n.operand,ast.Constant):return num(-n.operand.value)
    if isinstance(n,ast.Name):return n.id.replace('__AT__','@')
    if isinstance(n,ast.Attribute):
        b=n.value
        if isinstance(b,ast.Name):
            p={'t':'mdt_','v':'MDAE_','mod':'modifier@','bl':'building_level@'}.get(b.id)
            if p:return p+n.attr
            if b.id=='g':return 'global.'+n.attr
        x=atom(b);return None if x is None else x+'.'+n.attr
    if isinstance(n,ast.Subscript):
        a=atom(n.value);i=atom(n.slice)
        if a is None or i is None:return None
        return f'{a}^{i}'
    return None
def ops(n):
    a=atom(n)
    if a is not None:return ['value = '+a]
    if isinstance(n,ast.BinOp):
        L=ops(n.left);return L+[f'{OPS[type(n.op)]} = {opd(n.right)}']
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):return ops(n.operand)+['multiply = -1']
    if isinstance(n,ast.Call):
        f=n.func.id;A=n.args
        if f in('max','min'):
            L=ops(A[0])
            for x in A[1:]:L=L+[f'{f} = {opd(x)}']
            return L
        if f=='clamp':return ops(A[0])+[f'clamp = {{ min = {opd(A[1])} max = {opd(A[2])} }}']
        if f=='round':return ops(A[0])+['round = yes']
        if f=='mod_':return ops(A[0])+[f'mod = {opd(A[1])}']
    raise Exception('expr '+ast.dump(n))
def opd(n):
    a=atom(n);return a if a is not None else '{ '+' '.join(ops(n))+' }'
def expr(s):
    n=ast.parse(s.strip().replace('@','__AT__'),mode='eval').body;return opd(n)
def name(s):
    n=ast.parse(s.strip().replace('@','__AT__'),mode='eval').body;a=atom(n)
    if a is None:raise Exception('name '+s)
    return a
def splittop(s,ch):
    out=[];d=0;cur=''
    for c in s:
        if c in '({':d+=1
        if c in ')}':d-=1
        if c==ch and d==0:out.append(cur);cur=''
        else:cur+=c
    out.append(cur);return [x.strip() for x in out if x.strip()]
FN={'focus':'has_completed_focus','idea':'has_idea','flag':'has_country_flag','sflag':'has_state_flag','mission':'has_active_mission','tech':'has_tech','tag':'original_tag','hasvar':'has_variable','decision':'has_decision','gflag':'has_global_flag'}
def cond1(s):
    s=s.strip()
    if s[0]=='!':return f'NOT = {{ {cond1(s[1:])} }}'
    if s[0]=='{':return s[1:-1].strip()
    m=re.match(r'(\w+)\((.*)\)$',s)
    if m:
        f,a=m[1],m[2]
        if f=='any':return 'OR = { '+' '.join(cond1(x) if len(splittop(x,'&'))==1 else 'AND = { '+conds(x)+' }' for x in splittop(a,'|'))+' }'
        if f=='all':return 'AND = { '+conds(a)+' }'
        if f=='yes':return f'{a} = yes'
        if f=='no':return f'{a} = no'
        if f in FN:return f'{FN[f]} = {a}'
    m=re.match(r'(.+?)\s*(>=|<=|==|!=|>|<)\s*(.+)$',s)
    if not m:raise Exception('cond '+s)
    l,o,r=name(m[1]),m[2],expr(m[3])
    if r.startswith('{'):raise Exception('cond needs a plain right side: '+s)
    if re.match(r'-?[\d.]+$',l):raise Exception('a number on the left side of a comparison is not safe in the game: '+l+' '+o+' '+r)
    c={'>':'>','<':'<','>=':'<','<=':'>','==':'=','!=':'='}[o];x=f'check_variable = {{ {l} {c} {r} }}'
    return f'NOT = {{ {x} }}' if o in('>=','<=','!=') else x
def conds(s):return ' '.join(cond1(x) for x in splittop(s,'&'))
ASS={':=':('set_variable','set_temp_variable'),'+=':('add_to_variable','add_to_temp_variable'),'-=':('subtract_from_variable','subtract_from_temp_variable'),'*=':('multiply_variable','multiply_temp_variable'),'/=':('divide_variable','divide_temp_variable')}
def compile_(src):
    """returns nested list text"""
    lines=[l.rstrip() for l in src.split('\n')];out=[];st=[]   # stack of indents
    def close(ind):
        while st and st[-1]>=ind:st.pop();out.append('}')
    i=0
    while i<len(lines):
        l=lines[i];i+=1
        if not l.strip():continue
        while l.rstrip().endswith('\\'):l=l.rstrip()[:-1]+' '+lines[i].strip();i+=1
        ind=len(l)-len(l.lstrip());s=l.strip()
        if s[0]=='#':
            # a comment belongs to the statement that follows it
            j=i
            while j<len(lines) and (not lines[j].strip() or lines[j].strip()[0]=='#'):j+=1
            if j<len(lines):close(len(lines[j])-len(lines[j].lstrip()))
            out.append(s);continue
        close(ind)
        m=re.match(r'(if|elif) (.*):$',s)
        if m:out.append(('if' if m[1]=='if' else 'else_if')+' = { limit = { '+conds(m[2])+' }');st.append(ind);continue
        if s=='else:':out.append('else = {');st.append(ind);continue
        m=re.match(r'while (.*):$',s)
        if m:out.append('while_loop_effect = { limit = { '+conds(m[1])+' }');st.append(ind);continue
        m=re.match(r'(every_\w+|random_\w+|var:\S+|ROOT|PREV|THIS|\w+)(?: where (.*))?:$',s)
        if m:out.append(m[1]+' = {'+(' limit = { '+conds(m[2])+' }' if m[2] else ''));st.append(ind);continue
        m=re.match(r'([\w.@^:\[\]]+)\s*(:=|\+=|-=|\*=|/=)\s*(.+)$',s)
        if m:
            n=name(m[1]);tmp=n.startswith('mdt_') or n.startswith('~');e=expr(m[3]);o=m[2]
            if o!=':=' and e[0]=='{':
                # Millennium Dawn never puts a formula block into add_to_temp_variable and its sisters, so write it as a plain set
                e='{ '+e[1:-1].strip()+f" {'add' if o=='+=' else 'multiply'} = {n} }}" if o in('+=','*=') else f"{{ value = {n} {'subtract' if o=='-=' else 'divide'} = {e} }}";o=':='
            out.append(f'{ASS[o][tmp]} = {{ {n} = {e} }}');continue
        m=re.match(r'temp ([\w.@^\[\]]+)\s*:=\s*(.+)$',s)
        if m:out.append(f'set_temp_variable = {{ {name(m[1])} = {expr(m[2])} }}');continue
        m=re.match(r'(\w+)!$',s)
        if m:out.append(m[1]+' = yes');continue
        out.append(s)
    close(0);return '\n'.join(out)
TOK=re.compile(r'"(?:[^"\\]|\\.)*"|#[^\n]*|[{}]|[<>=]|\n|[^\s{}<>=#"]+')
def pretty(txt,width=110):
    """one statement per line, tabs, short blocks on one line, comments kept"""
    toks=[t for t in TOK.findall(txt)]
    pos=0
    def block(top):
        nonlocal pos
        items=[]
        while pos<len(toks):
            t=toks[pos]
            if t=='\n':pos+=1;continue
            if t=='}':
                if top:raise Exception('extra } near '+' '.join(toks[max(0,pos-20):pos]))
                pos+=1;return items
            if t[0]=='#':items.append(('#',t));pos+=1;continue
            pos+=1
            if pos<len(toks) and toks[pos] in '=<>' :
                o=toks[pos];pos+=1
                if toks[pos]=='{':pos+=1;items.append((t,o,block(False)))
                else:items.append((t,o,toks[pos]));pos+=1
            elif t=='{':items.append((None,None,block(False)))
            else:items.append((t,))
        if not top:raise Exception('missing }')
        return items
    tree=block(True)
    def inline(it):
        if it[0]=='#':return None
        if len(it)==1:return it[0]
        if isinstance(it[2],list):
            p=[inline(x) for x in it[2]]
            if any(x is None for x in p):return None
            b='{ '+' '.join(p)+' }' if p else '{ }'
            return b if it[0] is None else f'{it[0]} {it[1]} {b}'
        return f'{it[0]} {it[1]} {it[2]}'
    NOINL={'if','else_if','else','every_owned_state','every_other_country','while_loop_effect','for_loop_effect','limit'}
    out=[]
    def emit(it,d,top=False):
        tab='\t'*d
        if it[0]=='#':out.append(tab+it[1]);return
        s=inline(it)
        many=len(it)==3 and isinstance(it[2],list) and (len(it[2])>1 and it[0] in NOINL or top or (it[0] in('if','else_if','else') ))
        if s is not None and len(s)+4*d<=width and not (many and not (it[0]=='limit' and len(it[2])==1)):out.append(tab+s);return
        if len(it)<3 or not isinstance(it[2],list):out.append(tab+s);return
        out.append(tab+(f'{it[0]} {it[1]} {{' if it[0] else '{'))
        for x in it[2]:emit(x,d+1)
        out.append(tab+'}')
    for k,it in enumerate(tree):
        if k and it[0]!='#' and tree[k-1][0]!='#' or (k and it[0]=='#' and tree[k-1][0]!='#'):out.append('')
        emit(it,0,True)
    return '\n'.join(out)+'\n'
import os,json
P=dict(slump=1,ltop=100,ltol=8,lslope=0.25,lrisk=0.0,dflt=1,dcost=75,dinf=50,print_w=0,infra_w=1,chips=1,rich=3,civ_years=6,thr=0.1,sig=1,lam0=0.15,lamk=1,lams=0.2,unrest=1,prev=1,ppcap=40,cbmax=8,bail=-6,burx=-99,prodm=60,lbar=1.15,lback=0.7,lciv=5,lfl=-25,lnorm=0.2,lone=0.35,oilmin=1,tfew=6,fbuy=30,fimp=45,plan=0,cfirst=0,cforce=0,cuntil=2008,dryl=1,silo=1,tdn=9,wk0=1,disc=0.2,lfl2=-40,save=2,runciv=2,runciv1=3,runbar=0.2,runbar1=0.12,nplan=52,nbuy=20,nloan=13,pts=4,trade=1,offer=40,un=1,boom=1,trace=0,oilmore=0.0465,oilshare=0.7,fbig=150,fac=1,facw=1,staff=1,swork=1)   # numbers to tune
P.update(json.loads(os.environ.get('MDP','{}')))
# construction of one factory: thousands of points a year (py), the same times 100 for shares of the GDP (pw), a week with loss (pq), slots two years of building fill (pslot)
r=lambda x:float(f'{x:.4g}')
P.update(py=r(P['pts']*.365),pw=r(P['pts']*36.5),pq=r(P['pts']*.007),pslot=r(P['pts']*.025),offer2=P['offer']+4)
def build(src):return pretty(compile_(re.sub(r'§(\w+)§',lambda m:str(P[m[1]]),src)))
if __name__=='__main__':
    print(build('''
# demo
MDAE_demo:
    t.gdp := max(gdp_total, 0.05)
    t.x := (t.gdp*3 + mod.foo_factor)/max(1000, g.productivity_center)
    if t.x > 2 & !idea(depression) & any(flag(a) | t.x < 5 & flag(b)):
        v.res := clamp(t.x*-1, 0, 5) + 1
        # inner note
        every_owned_state where {is_controlled_by = ROOT} & sflag(x):
            t.y += bl.infrastructure*0.125
    elif t.x >= 1:
        ingame_update_setup!
    else:
        log = "[GetDateText]: hello [?mdt_x|2]"
    arr[t.i] := 5
'''))
