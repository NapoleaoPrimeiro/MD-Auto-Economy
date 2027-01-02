"""Small indentation language -> HOI4 script. Keeps the mod source short and makes sign/bracket mistakes hard.
 t.x := expr      set_temp_variable mdt_x      v.x := expr   set_variable MDAE_x      NAME := expr  set_variable NAME
 +=  -=  *=       add/subtract/multiply
 if A & !B & any(C | D):   /  elif ...:  /  else:
 every state / every country / scope blocks: 'every_owned_state: cond & cond'  or raw 'xyz = {' lines pass through
"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import ast,re
OPS={ast.Add:'add',ast.Sub:'subtract',ast.Mult:'multiply',ast.Div:'divide'}
def num(x):
    x=float(x);s=f'{x:.5f}'.rstrip('0').rstrip('.');s=s if s not in('-0','') else '0'
    assert abs(float(s)-x)<=abs(x)*.03,('the game only knows five decimals',x);return s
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
class Fold(ast.NodeTransformer):
    """a setting of 0 or 1 leaves no needless step behind: x*1 = x, x*0 = 0, x + 0 = x"""
    def visit_BinOp(self,n):
        self.generic_visit(n);c=lambda x:x.value if isinstance(x,ast.Constant) else None;a,b=c(n.left),c(n.right);o=type(n.op)
        if o is ast.Mult:
            if a==0 or b==0:return ast.Constant(0)
            return n.left if b==1 else n.right if a==1 else n
        if o is ast.Add:return n.left if b==0 else n.right if a==0 else n
        if o is ast.Sub and b==0 or o is ast.Div and b==1:return n.left
        return n
def expr(s):
    n=ast.parse(s.strip().replace('@','__AT__'),mode='eval').body;return opd(Fold().visit(n))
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
P=dict(rec=0,wary=0,wsign=0,fppc=0,revt=0,enow=0,late=0,fls=0,dtopl=0,kpc=0,lsi=0,dptn=0,lnl=0,pgt=0.002,rawb=0,crs=0,odr=0,rcost=10,subl=0,stopf=0,one1=0,armc=0,armp=15,armd=0,armb=0.3,ppst=0,calmx=0,idl=0,idlp=150,idlb=20,opn=0,gdfl=9,dtop=0,dcsh=0,lz=0,lzn=3,lzu=0.15,lzk=1.5,infl0=0,infn=0,burp=0,abrk=0,ppans=0,mil0=0,lawl=0,portev=0,fjobt=0.2,wfull=0,wback=0,backr=0,backt=0,fixev=0,fjob=0,fjobc=0.8,fjobk=1.5,fjobp=0.1,fjobo=0,twice=0,nbrk=0,nlb=0,homeh=0,farmev=0,ppg=0,ppb=0,cgrow=0,brki=0,cbf=0,cbfut=0,bigb=0,mrg=0,calmb=0,infx=0,fxf=0,fxl=0.5,endn=0,lockh=0,fsrv=0,fhor=3,fg0=20,infbr=0,slow=0,slowl=0.3,brkg=40,brkp=0,brkr=0,brkrw=5,fpause=0,fpaub=0.99,brkm=1,backp=0,burm=0,brks=1,brkc=0,warnl=1,brkf=0,brkd=0,ask=0,asklate=0.1,asktop=45,fleew=0,dinf2=25,fleev=60,sw=0,swh=2,sw1=1,sw0=0.3,swd=180,jump=0,infdq=40,infd=0,infdh=5,popw=0,stafb=-1,labor=0,labf=0.85,labo=1,labs=0.8,hopeu=0,hopem=0.2,hopef=0,lamu=0,lami=8,calmf=0,maintp=0,autofuel=0,evans=0,epol=0,plead=5,armlook=0,cbarm=0,endk=0,endq=0.88,endw=0,hopl=0,brk=0,bailr=0,bailp=0,imfl=0,imfv=0.05,imfm=1,imfp=0.15,early=0,satk=0.8,satj=4,stafp=0,dual=0,mode0=0,g_lam0=0.03,g_lcap=0.03,g_lcap2=1.0,g_lr0=0.5,g_lr1=1.0,g_flo=-50,g_lnorm=-50,g_lfl=-60,g_cyint=99,g_cyint2=99,g_lslope=0.218,g_ltol=16,g_ltop=153,g_kciv=1,g_koff=1,g_kagr=1,g_kchp=1,g_kcmp=1,cbmax2=4.31,cbinf=0.25,infcap=0,infc0=0.3,infc1=9,infc2=0.1,infs=5,khot=0.5,cbhot=20,proj=0,prjm=1,prjf=-60,ctl=0,fli=14,flt=4,flg=0.1,flk=1,li0=99,li1=20,infm=0,karm=0.25,karmw=5,kinfb=0.0765,kinfc=0.3,kprint=0.01,kcb=3,cbtop=8,minf=0.12,minf2=0.6,pinf=-4,lcap=2.5,lcap2=2.5,lr0=0.3,lr1=0.8,cyint=14,cyint2=9,hmin=0,hmax=12,onef=0.15,mila=0,milm=0,milf=2,offl=0,cons=0,nukl=0,wloss=0.25,bfv=1,bfvlow=22,wom=0,itv=1,aut=1,cycw=1,cycl=1,prodc=0,ppdcap=6,ppdsoft=-5,ppdinc=3.5,slotv=1,slotc=-2,sats=0,trt=1,trn=4,trp=1,trt0=2.5,trt1=0.7,trf=0,trv=0.5,spy=5,spc=4,lockl=400,lockt=120,slump=1,ltop=100,ltol=8,lslope=0.25,lrisk=0.0,dflt=1,dcost=75,dinf=50,print_w=0,infra_w=1,chips=1,rich=3,civ_years=6,civa=0,civb=2,endy=0,yplan=15,yext=10,thr=0.1,sig=1,lam0=0.15,lamk=1,lams=0.2,unrest=1,prev=1,ppcap=40,cbmax=8,bail=-6,burx=-99,prodm=60,lbar=1.15,lback=0.7,lciv=5,lfl=-25,lnorm=0.2,lone=0.35,oilmin=1,tfew=6,fbuy=30,fimp=45,plan=0,cfirst=0,cforce=0,cuntil=2008,dryl=1,silo=1,tdn=9,wk0=1,disc=0.2,lfl2=-40,save=2,runciv=2,runciv1=3,runbar=0.2,runbar1=0.12,nplan=52,nbuy=20,nloan=13,pts=4,trade=1,hold=38,flo=0,floc=0,flod=100,floi=99,offer=44,un=1,boom=1,trace=0,oilmore=0.0465,oilshare=0.7,fbig=150,fac=1,facw=1,staff=1,swork=1)   # numbers to tune
# found with 2,100 random games of 10 to 20 years in 100 countries, then checked directly against the old values (24 countries, 25 years)
P.update(cbmax=4.31,cycl=0.735,cycw=1.83,dcost=62.4,fbuy=23.4,fimp=75.5,hold=38,kcw=0.744,kkeep=2.3,kl_bur=1.16,kl_edu=0.809,kl_pol=1.48,kl_soc=1.15,kone=0.838,kpg=1.55,kpow=0.976,kpp=0.558,kres=1.41,ksig=0.785,lam0=0.0765,lamk=0.652,lams=0.405,lback=0.76,lciv=6.91,lfl=-42,lnorm=0.284,lockl=622,lockt=150,lone=0.385,lslope=0.218,ltol=16,ltop=153,ppcap=24.9,prodm=112,rich=1.79,runbar=0.151,runciv=2.93,save=1.68,sig=1.66,slotc=-4.28,slotv=0.797,thr=0.112,trt0=1.98,trt1=0.974,unrest=0.61,
    km={'112': 1.52, '72': 0.923, '73': 1.47, '82': 0.898, '83': 0.643, '94': 0.821},yplan=25,plan5=7,plan10=10)   # plan5, plan10: years of the plan when the player says 5 or 10 years
# version 1.2: goals fastest growth and balanced in one mod; power plants only for real demand; answers marked in event windows; standing order for fuel
P.update(dual=1,bailp=0.5,bailr=10,armlook=-1.4,cbarm=20,epol=1,kpow=0.95,plead=3,evans=1,autofuel=1,maintp=1)
# calm: budgets for calm may be borrowed with the growth goal, but only where they can still win; borrowed money costs calm while interest is above 8%
P.update(calmf=200,hopeu=0.25,hopem=0.3,hopef=0.5,unrest=2,lamu=0.1)
# workers where they bring the most, more people, and with the growth goal a lasting deficit that keeps prices (and with them building speed and productivity) going up:
# 12% more GDP after 10 years and 22% after 15 in twelve rich countries, no change in poor ones
P.update(labor=1,stafp=0.5,stafb=0,popw=1,infd=0.00375)
# the smallest economies. fmax: a focus whose fixed price is more than half of the GDP waits, unless many people have no job (a first factory multiplies such an economy whatever it costs).
# Limits between 30% and 70% are equally good for the GDP; without one 19 of 58 small and middle countries collapse in 10 years instead of 11 to 13 (growth goal), with the balanced goal 20 of 72 instead of 8.
# wpack: workers also leave an almost empty factory, although that takes many clicks. Below 10 billion GDP this brings about a quarter more after 10 years
P.update(fmax=0.5,wpack=1,g_fdeb=1)   # g_fdeb: growth goal, no dear focus when the debt would pass this share of the GDP. 18 instead of 32 collapses in 108 games of small countries for 2% less GDP; .75 to 1.25 are equally good
P.update(docks=0,dockr=0.25,nat=0,natmin=0.01,kid=0,natq=0)   # docks: dockyards with the army goal, nat: special decisions of countries
P.update(json.load(open(HERE+'data/settings.json')))   # the numbers of the released version
P.update(json.loads(os.environ.get('MDP','{}')))
VT='1.5' if P['nat'] or P['docks'] else '1.4';P['VERT']=VT   # version in the texts
# construction of one factory: thousands of points a year (py), the same times 100 for shares of the GDP (pw), a week with loss (pq), slots two years of building fill (pslot)
r=lambda x:float(f'{x:.4g}')
P.update(py=r(P['pts']*.365),pw=r(P['pts']*36.5),pq=r(P['pts']*.007),pslot=r(P['pts']*.025),offer2=P['offer']+4)
# tuning knobs: 1 (or nothing) = the normal mod, and then nothing is written into the script
for _k in('kpg','kcw','kone','kpp','ksig','kciv','koff','kagr','kchp','kcmp','knet','kral','kl_bur','kl_pol','kl_edu','kl_hea','kl_soc','kkeep','kopen','kpow','kres','kciv_e','koff_e','kagr_e'):P.setdefault(_k,1)
P.update(lis=r(1/max(P['li1']-P['li0'],0.1)),lrs=r(1/(P['lr1']-P['lr0'])),lcapd=r(P['lcap2']-P['lcap']),g_lrs=r(1/(P['g_lr1']-P['g_lr0'])),g_lcapd=r(P['g_lcap2']-P['g_lcap']),lslopm=-P['lslope'],g_lslopm=-P['g_lslope'])
P.setdefault('gdiv',15);P.setdefault('gpar',2.5)
P.setdefault('km',{})
def knob(src,line,name,var=None,before=False):
    """adds 'var *= knob' after (or before) the only line of src that starts like this"""
    if P[name]==1:return src
    L=src.split('\n');i=[k for k,l in enumerate(L) if l.strip().startswith(line)];assert len(i)==1,(name,line,len(i))
    l=L[i[0]];ind=l[:len(l)-len(l.lstrip())];var=var or l.split()[0]
    L.insert(i[0]+(0 if before else 1),f'{ind}{var} *= {P[name]}');return '\n'.join(L)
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
