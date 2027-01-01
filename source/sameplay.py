"""sameplay.py OUT A B TAGS YEARS [root=] [p=4] : plays the same games (panel, events) with two builds and says whether every year is the same"""
import sys,json,subprocess
A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=',1) for a in sys.argv if '=' in a);out,a,b,T,Y=A
subprocess.run(['rm','-f',out]);subprocess.run([sys.executable,'cmp4.py',out,Y,T,'77',f'a={a}:panel:adv',f'b={b}:panel:adv','events','p='+O.get('p','4'),'root='+O.get('root','md203')],stdout=subprocess.DEVNULL)
R={}
for l in open(out):
    r=json.loads(l);R[r['t'],r['m']]=r
n=0
for t in T.split(','):
    x,y=R[t,'a'],R[t,'b'];s=x.get('Y')==y.get('Y') and 'err' not in x;n+=s
    if not s:print(t,'DIFFERENT',x.get('err',x.get('Y'))[-2:],y.get('err',y.get('Y'))[-2:])
print(n,'of',len(T.split(',')),'games the same')
