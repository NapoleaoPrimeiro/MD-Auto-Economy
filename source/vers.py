"""vers.py : names that are different in Millennium Dawn 2.0.3 and 2.1 (developers' files of 31 December 2026).
The mod asks for them through triggers of its own. The game reads such a name only while it runs, and only the one that belongs to the running version, so neither version writes an error"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
SP=HERE
# name in 2.0.3 -> name in 2.1 (same year, same cost, same effects; checked by verify())
TECH={**{f'reactor{i}':f'reactor_{i:02d}' for i in range(1,13)},
'fuel_efficiency':'fuel_efficiency_01',**{f'fuel_efficiency{i}':f'fuel_efficiency_{i:02d}' for i in range(2,7)},**{f'fuel_efficiency_{i}':f'fuel_efficiency_{i:02d}' for i in range(7,10)},
'early_renewables':'renewable_01','renewables':'renewable_02','improved_renewables':'renewable_03','advanced_renewables':'renewable_04','modern_renewables':'renewable_05','improved_modern_renewables':'renewable_06','advanced_modern_renewables':'renewable_07','early_renewables_9':'renewable_08',
**{f'renewables_{i}':f'renewable_{i:02d}' for i in range(9,14)}}
EQUIP={'AA_Equipment':'anti_air_type','L_AT_Equipment':'anti_tank_type','H_AT_Equipment':'heavy_anti_tank_type','artillery_equipment':'artillery_type'}
SIGN='''# Millennium Dawn 2.1 and newer: these variables do not exist in 2.0.3
MDAE_new_version = {
	OR = {
		has_variable = global.world_trade_factor
		has_variable = treasury_rate_with_interest
	}
}
'''
def both(name,ask,old,new):
    """a trigger that asks for the name of the version that is running; [N] stands for the name"""
    return f'''{name} = {{
	OR = {{
		AND = {{
			NOT = {{ MDAE_new_version = yes }}
			meta_trigger = {{
				text = {{ {ask} }}
				N = "{old}"
			}}
		}}
		AND = {{
			MDAE_new_version = yes
			meta_trigger = {{
				text = {{ {ask} }}
				N = "{new}"
			}}
		}}
	}}
}}
'''
def triggers(techs,weapons):
    """techs: names; weapons: (name, how many)"""
    s='\n'+SIGN+'# Technologies with a new name in 2.1: does the country have it, does it research it now\n'
    for t in sorted(techs):s+=both('MDAE_tech_'+t,'has_tech = [N]',t,TECH[t])+both('MDAE_lab_'+t,'is_researching_technology = [N]',t,TECH[t])
    s+='# Weapons with a new name in 2.1: are there more than this many to spare\n'
    for w,k in weapons:s+=both('MDAE_has_'+w,f'has_equipment = {{ [N] > {k} }}',w,EQUIP[w])
    return s
def words(root):
    """every word in the scripts of a version (check10.py keeps the same list)"""
    import glob,os,pickle,re
    c=SP+'words_'+os.path.basename(root)+'.pkl'
    if os.path.exists(c):return pickle.load(open(c,'rb'))[0]
    W=set();D=set()
    for p in glob.glob(root+'/common/**/*.txt',recursive=True)+glob.glob(root+'/events/*.txt')+glob.glob(root+'/history/**/*.txt',recursive=True)+glob.glob(root+'/interface/*.gfx'):
        t=re.sub(r'#.*','',open(p,encoding='utf-8-sig',errors='ignore').read());W|=set(re.findall(r'[\w]+',t))
        if '/scripted_' in p:D|=set(re.findall(r'^(\w+) *= *\{',t,re.M))
    pickle.dump((W,D),open(c,'wb'));return W
def verify():
    import sys;sys.path.insert(0,SP);import world
    a,b=world.data(SP+'md203').techs,world.data(SP+'md').techs;f=('industry.txt','engineering.txt')
    gone={n for n in a if a[n]['file'] in f and n not in b};new={n for n in b if b[n]['file'] in f and n not in a}
    assert gone==set(TECH) and new==set(TECH.values()),(gone^set(TECH),new^set(TECH.values()))
    for o,n in TECH.items():
        assert a[o]['year']==b[n]['year'] and a[o]['cost']==b[n]['cost'],(o,n)
        if a[o]['mod']!=b[n]['mod']:print('other effects',o,n,a[o]['mod'],b[n]['mod'])
        P=[TECH.get(q,q) for q in a[o]['paths']]
        if sorted(P)!=sorted(b[n]['paths']):print('other followers',o,P,b[n]['paths'])
    print(len(TECH),'names checked')
if __name__=='__main__':verify()
