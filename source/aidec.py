"""aidec.py   the decisions the game's AI takes: every untargeted decision of Millennium Dawn, with its own conditions, price and AI weight"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import glob,os,pickle,collections,sys
sys.path.insert(0,HERE)
import world
from pdx import parse
from world import Fr,isnum
SKIP=('Cheat Decisions.txt','formable_nation_decisions.txt','Civil War Decisions.txt','International Recognition.txt','zombie_mode.txt','un_voting_decisions.txt','EU_voting_decisions.txt','bankruptcy_decisions.txt','00_research_slot_decisions.txt','investments_decisions.txt')
def load(root):
    p=world.SP+'decs_'+os.path.basename(root)+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))   # written only by the line at the end of this function
    CAT={}
    for f in sorted(glob.glob(root+'/common/decisions/categories/*.txt')):
        for c,_,b in parse(open(f,encoding='utf-8-sig',errors='replace').read()):
            if isinstance(b,list):CAT[c]={a:z for a,_,z in b if a in('allowed','visible','available')}
    D={}
    for f in sorted(glob.glob(root+'/common/decisions/*.txt')):
        n=os.path.basename(f);T=parse(open(f,encoding='utf-8-sig',errors='replace').read())
        C={k[1:]:float(z) for k,_,z in T if k.startswith('@') and isinstance(z,str) and isnum(z)}
        for c,_,b in T:
            if c.startswith('@') or not isinstance(b,list):continue
            for k,_,x in b:
                if not isinstance(x,list):continue
                d={a:z for a,_,z in x}
                if 'days_mission_timeout' in d or 'activation' in d or any(q in d for q in('targets','target_trigger','target_array','state_target','target_root_trigger')):continue
                D[k]=dict(d,_file=n,_cat=c,_C=C)
    pickle.dump((D,CAT),open(p,'wb'));return D,CAT
class Dec:
    """registers the decisions of the country with the world (so that scripts can activate them too) and lets the AI choose"""
    def __init__(X,A):
        W=A.W;X.W=W;X.A=A;X.me=A.me;D,CAT=load(W.root);fr=Fr(A.me);X.L=[];X.once=set();X.used=collections.Counter();X.bad=collections.Counter()
        ok=lambda b,C:A.ok(W.trig(b,{**W.consts,**C}),fr)
        old=dict(W.facdecs());X.reg=dict(old);cc={}
        for n,d in D.items():
            C=d['_C'];c=CAT.get(d['_cat'],{})
            if d['_cat'] not in cc:cc[d['_cat']]=ok(c.get('allowed',[]),{})
            if not cc[d['_cat']] or not ok(d.get('allowed',[]) if isinstance(d.get('allowed'),list) else [],C):continue
            num=lambda k,z=0.0:W.val(d[k],{**W.consts,**C}) if isinstance(d.get(k),str) else (lambda f,z=z:z)
            t=lambda k,s=d,C=C:W.trig(s[k],{**W.consts,**C}) if isinstance(s.get(k),list) else None
            e=dict(n=n,cost=num('cost'),days=num('days_remove'),wait=num('days_re_enable'),mod={},raw=[(a,W.val(z,{**W.consts,**C})) for a,_,z in d.get('modifier',[]) if isinstance(z,str)],
                   tests=[q for q in(t('visible',c),t('available',c),t('visible'),t('available'),t('custom_cost_trigger')) if q],cancel=t('cancel_trigger'),rem=t('remove_trigger'),once=d.get('fire_only_once')=='yes',
                   ai=A.score(d['ai_will_do'],C) if isinstance(d.get('ai_will_do'),list) and d['_file'] not in SKIP and not n.startswith(('debug','cheat')) and not n.endswith('reset_flag') else None)
            X.reg[n]=e;W.E['fds_'+n]=(d.get('complete_effect',[]),C);W.E['fde_'+n]=(d.get('remove_effect',[]),C)
            if e['ai']:X.L.append(e)
        X.wait={}
        W.facdecs=lambda:X.reg;W.facdecide=lambda s,n:X.start(n) if s is X.me else None;W.facend=lambda s,n:X.end(n)
    def start(X,n):
        W=X.W;e=X.reg[n];me=X.me;fr=Fr(me);W.tmp.clear();days=e['days'](fr) if callable(e['days']) else e['days'];wait=e['wait'](fr) if callable(e['wait']) else e['wait']
        X.wait[n]=W.day+max(days,0)+wait if days>=0 else 1e9;X.used[n]+=1
        if e.get('once'):X.once.add(n)
        W.run('fds_'+n,me)
        if days:
            if 'raw' in e:e['mod']={a:v(fr) for a,v in e['raw']}
            me.ex['decisions'].add(n);me.ex.setdefault('decmod',[]).append(n);W.decq.append((W.day+days if days>0 else 1e9,me,n));W.mdirty=True
        else:W.run('fde_'+n,me)
    def end(X,n):
        L=X.me.ex.get('decmod',[])
        if n in L:L.remove(n)
        X.W.mdirty=True;X.W.tmp.clear();X.W.run('fde_'+n,X.me)
    def week(X,most=3):
        W=X.W;me=X.me;fr=Fr(me);C=[]
        for e in X.L:
            n=e['n']
            if n in X.once or X.wait.get(n,0)>W.day or n in me.ex['decisions']:continue
            W.tmp.clear()
            try:
                if not all(t(fr) for t in e['tests']):continue
                p=e['cost'](fr)*max(0,1+W.mod(me,'decision_cost_factor'))
                if p>me.ex['pp']:continue
                s=e['ai'](fr)
            except Exception as x:X.bad[f'{n}: {str(x)[:40]}']+=1;continue
            if s>0:C.append((s,n,p))
        C.sort(reverse=True)
        for s,n,p in C[:most]:
            W.tmp.clear()
            if p<=me.ex['pp'] and all(t(fr) for t in X.reg[n]['tests']):
                me.ex['pp']-=p;W.reason='ai decision'
                try:X.start(n)
                except Exception as x:X.bad[f'{n}: {type(x).__name__} {str(x)[:40]}']+=1
