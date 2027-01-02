"""the window stays open while the game runs: a program called hoi4 runs, the log grows, then the game closes. And the time for a log of 150 MB"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import os,subprocess,time,shutil,glob,sys
SP=HERE;os.chdir(SP);e={**os.environ,'HOME':SP+'pwsh/home','LANG':'pt_BR.UTF-8','POWERSHELL_TELEMETRY_OPTOUT':'1'};import readlog
one=open('rl/one/logs/game.log',encoding='utf-8',newline='').read()
def big():
    shutil.rmtree('rw/big',ignore_errors=True);os.makedirs('rw/big/logs');noise=('[21:00:00][2000.01.01.01][effectimplementation.cpp:7728]: 1:00, 1 January, 2000: France: focus FRA_something_long_enough_to_look_real\r\n'*400)
    with open('rw/big/logs/game.log','w',encoding='utf-8',newline='') as f:
        for l in one.split('\r\n')[:-1]:f.write(l+'\r\n'+noise)
    n=os.path.getsize('rw/big/logs/game.log')//10**6;t=time.time();p=subprocess.run(['pwsh/pwsh','-NoProfile','-File','logtool/save_logs.ps1','-LogDir','rw/big/logs','-Once'],env=e,capture_output=True,text=True);M=next(iter(readlog.read(readlog.texts(glob.glob('rw/big/MD*/BRA*')[0])).values()))['month'];print('big log',n,'MB: seconds',round(time.time()-t,1),'months',len(M),p.returncode);shutil.rmtree('rw/big')
def watch():
    shutil.rmtree('rw/w',ignore_errors=True);os.makedirs('rw/w/logs');shutil.copy('/bin/sleep','rw/hoi4');g=subprocess.Popen(['rw/hoi4','85']);k=int(len(one)*.4);f=open('rw/w/logs/game.log','w',encoding='utf-8',newline='');f.write(one[:k]);f.flush()
    t=time.time();p=subprocess.Popen(['pwsh/pwsh','-NoProfile','-File','logtool/save_logs.ps1','-LogDir','rw/w/logs','-Minutes','1'],env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);n=lambda:len(next(iter(readlog.read(readlog.texts(glob.glob('rw/w/MD*/BRA*')[0])).values()))['month'])
    time.sleep(12);a=n();f.write(one[k:int(len(one)*.7)]);f.flush();time.sleep(58);b=n();f.write(one[int(len(one)*.7):]);f.close();g.wait();out,_=p.communicate(timeout=30);print('while the game runs: months',a,'->',b,'-> after closing',n(),'| sittings',len(glob.glob('rw/w/MD*/BRA*/sitting_*')),'| ended by itself after',round(time.time()-t),'s, exit',p.returncode,'| whole log packed',len(glob.glob('rw/w/MD*/whole_logs/*.zip')));print(out[:900])
{'big':big,'watch':watch}[sys.argv[1]]()
