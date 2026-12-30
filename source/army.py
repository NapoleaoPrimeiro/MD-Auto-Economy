"""army.py: the starting army, fleet, air force and stockpile of every country, read from Millennium Dawn's own files. The upkeep is then charged by Millennium Dawn's own script"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,glob,os,re,collections,pickle
SP=HERE;sys.path.insert(0,SP)
from pdx import parse,isnum
class Units:
    def __init__(U,root):
        U.root=root;U.sub={};U.arch={}
        rd=lambda f:parse(open(f,encoding='utf-8-sig',errors='replace').read())
        for f in glob.glob(root+'/common/units/*.txt'):
            for k,_,b in rd(f):
                if k!='sub_units':continue
                for n,_,x in b:
                    if not isinstance(x,list):continue
                    d={a:z for a,_,z in x}
                    U.sub[n]=dict(need={a:float(z) for a,_,z in d.get('need',[]) if isnum(z)},mp=float(d.get('manpower',0)) if isnum(d.get('manpower')) else 0.0)
        par={}
        for f in glob.glob(root+'/common/units/equipment/*.txt'):
            for k,_,b in rd(f):
                if k!='equipments':continue
                for n,_,x in b:
                    if not isinstance(x,list):continue
                    d={a:z for a,_,z in x};par[n]=d.get('archetype') or d.get('parent') or n
        for n in par:
            a=n;c=0
            while par.get(a,a)!=a and c<9:a=par[a];c+=1
            U.arch[n]=a
        U.fuel={}
        for f in glob.glob(root+'/common/units/equipment/*.txt'):
            for k,_,b in rd(f):
                if k!='equipments':continue
                for n,_,x in b:
                    if isinstance(x,list):
                        z=[q for a,_,q in x if a=='fuel_consumption' and isnum(q)]
                        if z:U.fuel[n]=float(z[0])
    def ar(U,e):
        """equipment -> the archetype Millennium Dawn asks for. The duplicated archetypes (strike planes, transport planes, amphibious chassis ...) are written NAME_1, NAME_2"""
        return U.arch.get(e) or re.sub(r'_\d+$','',e)
    def oob(U,name,A):
        f=U.root+'/history/units/'+name+'.txt'
        if not os.path.exists(f):A['missing'][name]+=1;return
        t=parse(open(f,encoding='utf-8-sig',errors='replace').read())
        for k,_,b in t:
            if k=='division_template':
                d={a:z for a,_,z in b};L=[n for q in('regiments','support') for n,_,_ in d.get(q,[]) if n]
                A['tpl'][d.get('name')]=(L,[n for n,_,_ in d.get('regiments',[]) if n])
        for k,_,b in t:
            if k=='units':
                for n,_,x in b:
                    if n=='division':U.div(x,A)
                    elif n in('fleet','navy'):U.fleet(x,A)
            elif k=='air_wings':U.air(b,A)
            elif k=='instant_effect':
                for n,_,x in b:
                    if n=='add_equipment_to_stockpile':U.stock(x,A)
    def div(U,x,A,n=1):
        d={a:z for a,_,z in x};t=A['tpl'].get(d.get('division_template'))
        if not t:A['missing']['template '+str(d.get('division_template'))]+=1;return
        q=float(d.get('start_equipment_factor',1)) if isnum(d.get('start_equipment_factor','1')) else 1.0;m=float(d.get('start_manpower_factor',1)) if isnum(d.get('start_manpower_factor','1')) else 1.0
        A['div'][0]+=n
        for s in t[0]:
            u=U.sub.get(s)
            if not u:A['missing']['unit '+s]+=1;continue
            A['bat'][s]+=n;A['mp'][0]+=u['mp']*n
            for e,z in u['need'].items():A['need'][U.ar(e)]+=z*n;A['army'][U.ar(e)]+=z*q*n
    def fleet(U,x,A):
        for n,_,z in x:
            if n=='ship':
                d={a:q for a,_,q in z}
                if 'definition' in d:A['ship'][d['definition']]+=1
            elif isinstance(z,list) and n in('task_force','fleet','navy'):U.fleet(z,A)
    def air(U,b,A):
        for n,_,x in b:
            if not isinstance(x,list):continue
            for e,_,z in x:
                if isinstance(z,list):
                    d={a:q for a,_,q in z}
                    if isnum(d.get('amount')):A['air'][U.ar(e)]+=float(d['amount'])
    def stock(U,x,A):
        d={a:z for a,_,z in x}
        if d.get('type') and isnum(d.get('amount')):A['stock'][U.ar(d['type'])]+=float(d['amount'])
    def new(U):
        A={k:collections.Counter() for k in('bat','army','need','ship','air','stock','missing')};A.update(tpl={},mp=[0.0],div=[0]);return A
    def settle(U,A):
        """the units start almost empty (start_equipment_factor 0.01) and are filled from the stockpile in the first weeks"""
        for e,z in A['need'].items():
            have=A['army'][e]+A['stock'][e];A['army'][e]=min(z,have);A['stock'][e]=have-A['army'][e]
        return A
_c={}
def units(root):
    if root not in _c:
        p=SP+'units_'+os.path.basename(root)+'.pkl'
        if os.path.exists(p):_c[root]=pickle.load(open(p,'rb'))   # written only by the next line
        else:
            import army;_c[root]=army.Units(root);pickle.dump(_c[root],open(p,'wb'))
    return _c[root]
if __name__=='__main__':
    U=units(SP+'md203');print(len(U.sub),'unit types',len(U.arch),'equipment')
    for t in('BRA','USA','EST','GRE'):
        A=U.new();fs=[os.path.basename(f)[:-4] for f in glob.glob(SP+f'md203/history/units/{t}_2000*')]
        for n in [x for x in fs if x.endswith(('_nsb','_bba','_mtg','_gdm')) and 'non' not in x]:U.oob(n,A)
        U.settle(A);print(t,'divisions',A['div'][0],'men',A['mp'][0],'battalions',dict(A['bat'].most_common(6)),'ships',dict(A['ship']),'air',dict(A['air'].most_common(8)),'army',dict(A['army'].most_common(8)),'stock',dict(A['stock'].most_common(8)),'missing',dict(A['missing'].most_common(6)))
