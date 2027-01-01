"""Part K: in the windows of economic events the answer that is best for the economy gets a green mark. Only the texts of these answers change, and only while the mod is on; the player still chooses.
The answers were measured with evopt.py: the simulator plays every answer of an event on for four years.
Difference between the best and the worst answer in % of GDP after four years: a big bank fails 14, banks in crisis 5, companies leave because of high debt 5,
consumers spend less 4, stock market boom 3 to 5, house prices fall 2. Answers that make no clear difference get no mark."""
import re,glob
import vers
from pdx import parse
SP=vers.SP;LANGS=('english','braz_por','french','german','japanese','korean','polish','russian','simp_chinese','spanish')
# event -> number of the best answer, and when: 1 always, 2 with few civilian factories, 3 with many, 4 with a small economy, 5 with a big one, 6 with a tiny one
BEST=[('econvent.2',0,1),('econvent.3',1,1),('econvent.4',0,1),('econvent.5',0,1),('econvent.10',1,1),('econvent.11',0,1),('econvent.12',0,1),
# companies leave because of high debt: 2.5% of the GDP, or one civilian factory? Only the biggest countries have so many factories that one of them is cheaper
('econvent.13',1,2),('econvent.13',0,3),
# after a financial collapse the other answer can end in a civil war
('bankruptcy.10',0,1),('bankruptcy.12',0,1),
# rebels burn down a factory or an office: rebuild it for 12.5 to 15.75 billion, or lose it. From 500 billion GDP on it is worth the money
]+[(f'protests.{i}',k,4+k) for i in(104,105,106) for k in(0,1)]+[
# power plants nobody asked for: 8.5 billion, and 30 billion for three of them. In an economy of less than 20 billion saying no brings about 27% more GDP after four years, in bigger ones both answers are equal
]+[('internal_factions_events.36',1,6),('internal_factions_events.21',0,6)]+[
# Italy: act against the Mafia. It mostly brings 50 to 100 Political Power and makes the Mafia weaker; always looking away costs 14% of the GDP in ten years
]+[(f'mafia.{i}',0,1) for i in(6,7,8,9,10,11,12,13,14,17,18,21,22,25,26)]+[(f'mafia.{i}',1,1) for i in(33,34,35,36)]
# a small country lives on a few farms, and three events want to turn one of them into something else
import dsl
if dsl.P['farmev']:BEST=BEST+[(f'internal_factions_events.{i}',1,9) for i in(31,32,33)]
# one-off prices that are small change for a big country and ruin for a tiny one: 8.5 billion for mosques (two new building slots and no bill with the other answer), 1.75 for cargo ships, 1.5 for a fuel depot
if dsl.P['fixev']:BEST=BEST+[('internal_factions_events.44',0,6),('internal_factions_events.25',3,10),('internal_factions_events.35',1,10)]
# port expansion: the dockyard it brings costs 0.3 to 2 billion a year before inflation (73% of the GDP of Tuvalu) and 1.5% of the GDP at once, and adds 1.5 billion GDP at most
if dsl.P['portev']:BEST=BEST+[('internal_factions_events.55',1,11)]
# answers that waste Political Power or make corruption worse, where another one brings nearly the same. Religious groups in the government: 4 months of Political Power for +10 opinion, or one month for +5;
# a sermon: two months for +5; the cadres: two months for +10; a shady oligarch: 150 to keep it quiet, or a trial that lowers corruption; a start-up: a month and the anger of two groups, or 0.2% of the GDP;
# loans and start-up money: 0.4% of the GDP instead of a month; company shares: 4% of the GDP, or +100; farmers: 10% of the GDP or 2.6%, or -5 opinion; shipyards: 5% of the GDP, or +75;
# a labour dispute: +10% building speed for a year with the companies; officials paid by cartels: 50 and +5% stability, or more corruption; a demonstration: 50 for nothing
PPA=[(f'internal_factions_events.{i}',k,1) for i,k in((38,1),(42,1),(41,2),(23,1),(1,2),(3,0),(4,2),(9,1),(18,2),(20,1),(7,0))]+[('cartel_event.43',0,1),('migrant_event.2',0,1)]
if dsl.P['ppans']:BEST=BEST+PPA
TEXT={11:'[MDAE_GetBestPort]',10:'[MDAE_GetBestMini]',9:'[MDAE_GetBestFarm]',1:'[MDAE_GetBest]',2:'[MDAE_GetBestFew]',3:'[MDAE_GetBestMany]',4:'[MDAE_GetBestPoor]',5:'[MDAE_GetBestRich]',6:'[MDAE_GetBestTiny]'}
MANY=50;RICH=500;TINY=20;MINI=5;PORT=200
def rows():
    on='has_country_flag = MDAE_enabled';f=lambda c:[(on+c,'MDAE_best_mark'),(None,'MDAE_empty')];n='check_variable = { industrial_complex_total %s '+str(MANY)+' }'
    return [('MDAE_GetBest',f('')),('MDAE_GetBestFew',f(' '+n%'<')),('MDAE_GetBestMany',f(' NOT = { '+n%'<'+' }')),
            ('MDAE_GetBestPoor',f(f' check_variable = {{ gdp_total < {RICH} }}')),('MDAE_GetBestRich',f(f' NOT = {{ check_variable = {{ gdp_total < {RICH} }} }}')),
            ('MDAE_GetBestTiny',f(f' check_variable = {{ gdp_total < {TINY} }}'))]+([('MDAE_GetBestFarm',f(f" check_variable = {{ agriculture_district_total < {dsl.P['farmev']} }}"))] if dsl.P['farmev'] else [])+([('MDAE_GetBestMini',f(f' check_variable = {{ gdp_total < {MINI} }}'))] if dsl.P['fixev'] else [])+([('MDAE_GetBestPort',f(f' check_variable = {{ gdp_total < {PORT} }}'))] if dsl.P['portev'] else [])
EN={'MDAE_best_mark':' §G(best for the economy)§!','MDAE_empty':''};PT={'MDAE_best_mark':' §G(melhor para a economia)§!','MDAE_empty':''}
def keys():
    """name of the answer's text -> kind; every answer must be the same in both versions of Millennium Dawn"""
    B={i for i,_,_ in BEST};o={}
    for r in('md203','md'):
        F={}
        for f in glob.glob(SP+r+'/events/*.txt'):
            s=open(f,encoding='utf-8-sig',errors='replace').read()
            if not any(i in s for i in B):continue
            for k,_,b in parse(s):
                if k!='country_event' or not isinstance(b,list):continue
                i=next((z for a,_,z in b if a=='id'),None)
                if i in B:F[i]=[next((z for a,_,z in q if a=='name' and isinstance(z,str)),None) for q in (z for a,_,z in b if a=='option')]
        o[r]=F
    assert o['md203'].keys()==B and o['md203']==o['md'],(o,)
    return {o['md203'][i][n]:TEXT[k] for i,n,k in BEST}
def texts():
    """language -> {name: Millennium Dawn's own text + mark}"""
    K=keys();R={}
    def read(l):
        T={}
        for r in('md','md203'):   # the released version counts, the newer one fills the languages this copy of it does not hold
            for f in glob.glob(f'{SP}{r}/localisation/{l}/**/*.yml',recursive=True):
                s=open(f,encoding='utf-8-sig',errors='ignore').read()
                if any(k in s for k in K):
                    for m in re.finditer(r'^\s*([\w.\-]+):\d*\s*"(.*)"',s,re.M):
                        if m[1] in K:T[m[1]]=m[2]
        return T
    E=read('english');assert K.keys()<=E.keys(),K.keys()-E.keys()
    for l in LANGS:
        T=E if l=='english' else {**E,**read(l)};R[l]={k:T[k].replace('\\"','').replace('"',"'")+K[k] for k in sorted(K)};assert not [v for v in R[l].values() if '"' in v]
    return R
