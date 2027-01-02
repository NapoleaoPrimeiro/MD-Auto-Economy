"""natdec.py [md203|md] : every decision of Millennium Dawn a player can press, with all its effects; sorts out the ones that only change the economy"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,collections,pickle,re;sys.path.insert(0,HERE)
import aidec,glob
from pdx import parse
SP=HERE
LOGIC={'if','else_if','else','limit','hidden_effect','random_list','effect_tooltip','random','every_owned_state','random_owned_state','random_owned_controlled_state','every_owned_controlled_state','every_controlled_state','random_controlled_state','random_core_state','every_core_state','capital_scope','ROOT','THIS','for_loop_effect','while_loop_effect','for_each_scope_loop','every_state','random_state','meta_effect'}
# never touch these: war, land, people in power, friends and enemies, armies, other countries' fate
BAD=re.compile(r'war|annex|puppet|transfer_state|core|claim|division|unit|army|navy|ship|manpower|party|popular|coalition|politic_|election|leader|character|advisor|autonomy|faction|guarantee|truce|peace|country_event|news_event|state_event|cosmetic|ruling|government|focus|civil|rebel|resist|complian|operative|nuke|missile|terror|relation|opinion|influence|alignment|outlook|equipment|stockpile|embargo|wargoal|state_owner|controller|demilit|dmz|sanction|scorer|scripted_gui|tech$|set_technology|militia|volunteer|spirit_swap|ideolog|drift|neutrality|communism|fascism|democratic|nationalist|recruit|raid|give_|white_peace|release|create_|add_to_war|declare|kill|retire|exile')
def flat(b,out,depth=0):
    for k,o,v in b:
        if k=='limit':continue
        if isinstance(v,list):
            if k in LOGIC or re.fullmatch(r'\d+|[A-Z][A-Z0-9]{2}|[\w.:^@]*',k) and depth<6 and k in LOGIC|{'0'} or re.fullmatch(r'\d+(\.\d+)?|[A-Z]{3}',k):
                if re.fullmatch(r'[A-Z]{3}',k):out.append(('scope '+k,''))
                flat(v,out,depth+1)
            else:
                out.append((k,v))
        else:out.append((k,v))
    return out
def load(root):
    D,CAT=aidec.load(SP+root);O={}
    for n,d in D.items():
        e=flat(d.get('complete_effect') or [],[])+flat(d.get('remove_effect') or [],[]);O[n]=dict(d=d,eff=e,mod=[(a,z) for a,_,z in d.get('modifier') or []])
    return O,CAT
if __name__=='__main__':
    r=sys.argv[1] if len(sys.argv)>1 else 'md203';O,C=load(r);c=collections.Counter();m=collections.Counter()
    for n,x in O.items():
        for k in {k for k,_ in x['eff']}:c[k]+=1
        for k,_ in x['mod']:m[k]+=1
    print(len(O),'untargeted decisions');print(*[f'{k}:{v}' for k,v in c.most_common(170)],sep='  ');print('\nmodifiers',*[f'{k}:{v}' for k,v in m.most_common(70)],sep='  ')
