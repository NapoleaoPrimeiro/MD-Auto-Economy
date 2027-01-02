"""logtest.py PWSH : hard cases for save_logs.ps1, every one with an answer that is known"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import sys,os,json,shutil,subprocess,zipfile,re,time,glob;sys.path.insert(0,HERE)
import readlog
from multiprocessing import Pool
SP=HERE;PW=SP+'pwsh/pwsh';B='rl/';os.chdir(SP);R=[]
def T(n,got,want=True):R.append(got==want);print('ok  ' if got==want else 'BAD ',n,'' if got==want else f'got {str(got)[:200]} instead of {str(want)[:200]}')
def run(d,*a,lang='pt_BR.UTF-8',tool=None):
    e={**os.environ,'HOME':SP+'pwsh/home','LANG':lang,'LC_ALL':lang,'POWERSHELL_TELEMETRY_OPTOUT':'1'};p=subprocess.run([PW,'-NoProfile','-File',tool or SP+'logtool/save_logs.ps1']+(['-LogDir',d+'/logs'] if not tool else [])+['-Once',*a],capture_output=True,text=True,env=e,timeout=110);return p.returncode,p.stdout+p.stderr
out=lambda d:sorted(x for x in os.listdir(d+'/MD_Auto_Economy_Logs') if x!='whole_logs') if os.path.isdir(d+'/MD_Auto_Economy_Logs') else []
def months(src):return {k:g['month'] for k,g in readlog.read(readlog.texts(src)).items()}
def mk(a):
    import rectest;rectest.play(*a[0],**a[1])
if __name__=='__main__':
    shutil.rmtree(B,ignore_errors=True)
    J=[((B+'one/logs','TG','BRA',3),dict(game=417)),((B+'x/est','TB','EST',2),dict(game=222)),((B+'x/pol','TA','POL',1.5),dict(game=333))]
    with Pool(3) as p:p.map(mk,J)
    G=lambda f:open(f,encoding='utf-8',newline='').read()
    one=G(B+'one/logs/game.log')
    # 1 numbers and files, in Brazil's way of writing numbers
    rc,o=run(B+'one');d=B+'one/MD_Auto_Economy_Logs/BRA_417';T('runs and tells it in Portuguese',(rc,'Salvo em' in o),(0,True));T('the game has its folder',out(B+'one'),['BRA_417'])
    T('files',sorted(os.listdir(d)),sorted(['SEND_THIS.zip','actions.txt','economy.csv','errors_001.txt','sitting_001.txt','summary.txt','weeks.csv','world.csv']))
    t=json.load(open(B+'one/logs/truth.json'))['truth'];M=months(d)['BRA_417'];T('36 months, all as in the game',(len(M),all(abs(M[int(y),int(m)]['gdp']-g)<.001 for y,m,g,*_ in t)),(36,True))
    c=open(d+'/economy.csv',encoding='utf-8-sig').read().split('\n');h=c[0].strip().split(';');row=c[1].strip().split(';');T('the table opens in a Brazilian Excel: ; between columns and , in numbers',(len(h),len(row),row[2],abs(float(row[2].replace(',','.'))-t[0][2])<.001),(len(h),len(h),row[2],True));T('table has all months',len([x for x in c if x.strip()]),37)
    T('the zip holds everything',sorted(zipfile.ZipFile(d+'/SEND_THIS.zip').namelist()),sorted(x for x in os.listdir(d) if x!='SEND_THIS.zip'));a=open(d+'/actions.txt',encoding='utf-8-sig').read()
    T('focuses and decisions of the country are there, also the one before the first record',(a.count(': focus BRA_'),a.count('Decision my_'),'before_everything' in a),(one.count(': Brazil: focus'),one.count(': Brazil: Decision'),True));T('nothing of other countries',('France' in a,'Rebels' in a),(False,False))
    T('errors: only ours, without the name of the user',(open(d+'/errors_001.txt',encoding='utf-8-sig').read().count('\n'),'Users/USER/' in open(d+'/errors_001.txt').read()),(2,True))
    s0={f:G(d+'/'+f) for f in os.listdir(d) if not f.endswith('zip')};run(B+'one');T('a second time changes nothing',(sorted(os.listdir(d)),{f:G(d+'/'+f) for f in s0}==s0),(sorted(list(s0)+['SEND_THIS.zip']),True))
    # 2 while the game runs: half the file, cut in the middle of a line, then all of it
    os.makedirs(B+'two/logs');k=int(len(one)*.6);open(B+'two/logs/game.log','w',encoding='utf-8',newline='').write(one[:k]);run(B+'two');n1=len(months(B+'two/MD_Auto_Economy_Logs/BRA_417')['BRA_417'])
    open(B+'two/logs/game.log','w',encoding='utf-8',newline='').write(one);run(B+'two');e=B+'two/MD_Auto_Economy_Logs/BRA_417';T('half a game, then the rest: one sitting, same tables',(n1<36,len(glob.glob(e+'/sitting_*')),G(e+'/economy.csv')==s0['economy.csv'],G(e+'/actions.txt')==s0['actions.txt']),(True,1,True,True))
    # 3 the next day: the save of month 20 loaded again, other numbers from there on
    L=one.split('\r\n');i=next(i for i,l in enumerate(L) if ';BRA;2001;9;' in l and ';W;' in l);day2='\r\n'.join(re.sub(r'(;M1;.*?;gdp=)[\d.]+',r'\g<1>9999.5',l).replace('[21:','[09:').replace('[22:','[10:') for l in L[i:])
    open(B+'two/logs/game.log','w',encoding='utf-8',newline='').write(day2);run(B+'two');M=months(e)['BRA_417'];T('next day, older save: two sittings, 36 months, new numbers from there on',(len(glob.glob(e+'/sitting_*')),len(M),M[2001,8]['gdp']<9000,M[2001,10]['gdp'],M[2002,12]['gdp']),(2,36,True,9999.5,9999.5));T('summary says two sittings','sessões: 2' in G(e+'/summary.txt'))
    # 4 three games in one log, a name with signs
    os.makedirs(B+'three/logs');open(B+'three/logs/game.log','w',encoding='utf-8',newline='').write(one+G(B+'x/est/game.log')+G(B+'x/pol/game.log'));run(B+'three');T('three games in one log',out(B+'three'),['BRA_417','EST_222','POL_333']);q=B+'three/MD_Auto_Economy_Logs/'
    T('each with its own months',(len(months(q+'BRA_417')['BRA_417']),len(months(q+'EST_222')['EST_222']),len(months(q+'POL_333')['POL_333'])),(36,24,18));T('a name with brackets works',G(q+'POL_333/actions.txt').count('(Third): focus')>1);T('goals in words',('equilíbrio' in G(q+'EST_222/summary.txt'),'exército' in G(q+'POL_333/summary.txt'),'crescimento' in G(q+'BRA_417/summary.txt')),(True,True,True))
    # 5 nothing to save
    os.makedirs(B+'five/logs');open(B+'five/logs/game.log','w').write('[21:00:00][no_game_date][a.cpp:1]: hello\r\n');rc,o=run(B+'five');T('a log without the mod',(rc,'Ainda não há linhas' in o,out(B+'five')),(0,True,[]));open(B+'five/logs/game.log','w').write('');rc,o=run(B+'five');T('an empty log',rc,0)
    os.makedirs(B+'six/logs');rc,o=run(B+'six');T('no log at all: says what to do',(rc,'Não encontrei' in o),(1,True))
    # 6 numbers with thousands signs and letters, English
    w=re.sub(r'(?<=gdp=)(\d)(\d{3}\.\d+)',r'\1,\2',one);os.makedirs(B+'sev/logs');open(B+'sev/logs/game.log','w',encoding='utf-8',newline='').write(w);rc,o=run(B+'sev',lang='en_US.UTF-8');z=G(B+'sev/MD_Auto_Economy_Logs/BRA_417/economy.csv').split('\n')[1].split(',');T('numbers like 2,188.1 and an English Excel',('Saved in' in o,z[2]),(True,row[2].replace(',','.')))
    eu=lambda x:x[::-1].replace('.',',',1)[::-1]
    w='\r\n'.join(re.sub(r'(?<==)-?[\d]+\.\d{3}(?=;|$)',lambda q:f'{float(q[0]):,.3f}'.replace(',','_').replace('.',',').replace('_','.'),l) if 'MDAEREC' in l and ';G;' not in l else l for l in one.split('\r\n'));assert '=2.188,1' in w;w=w.replace(';BRA;2001;',';BRA;2.001;');os.makedirs(B+'eig/logs');open(B+'eig/logs/game.log','w',encoding='utf-8',newline='').write(w);shutil.copy(B+'one/logs/error.log',B+'eig/logs/');run(B+'eig');q=B+'eig/MD_Auto_Economy_Logs/BRA_417'
    T('numbers in the European way: same tables, for the Python reader too',(G(q+'/economy.csv')==s0['economy.csv'],G(q+'/world.csv')==s0['world.csv'],G(q+'/summary.txt')==s0['summary.txt'],months(q)['BRA_417']==months(d)['BRA_417']),(True,)*4)
    # 7 finds the log by itself from the folder of the mod, with spaces and accents in the path
    h=B+'João da Silva/Paradox Interactive/Hearts of Iron IV';os.makedirs(h+'/logs');os.makedirs(h+'/mod/MD_Auto_Economy');shutil.copy('logtool/save_logs.ps1',h+'/mod/MD_Auto_Economy/');shutil.copy(B+'one/logs/game.log',h+'/logs/');rc,o=run('',tool=SP+h+'/mod/MD_Auto_Economy/save_logs.ps1');T('finds the folder by itself',(rc,out(h)),(0,['BRA_417']))
    print(len(R),'tests, wrong:',R.count(False))
