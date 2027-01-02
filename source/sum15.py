"""Summarize release reports without silently skipping missing or incomplete runs."""
import ast
from collections import Counter
import json
from pathlib import Path
import sys

errors = []
countries = set(json.loads(Path('gdp0.json').read_text()))

def check(condition, *message):
    if not condition:
        errors.append(' '.join(map(str, message)))

def report(build, name):
    path = Path('fin',build,name+'.txt')
    if not path.is_file():
        errors.append(f'Missing {path}')
        return ''
    text = path.read_text()
    check(text.strip() and 'Traceback' not in text, 'Empty or failed',path)
    return text

def rows(build, name, expected):
    text = report(build,name)
    records = [ast.literal_eval(line) for line in text.splitlines() if line.startswith('(')]
    check(len(records)==expected and len({r[0] for r in records})==expected
          and text.strip().splitlines()[-1].startswith('time '),build,name,'incomplete')
    if expected==231:
        check({r[0] for r in records}==countries,build,name,'country list')
    check(not any(r[1]=='CRASH' for r in records),build,name,'crash')
    return [r for r in records if r[1]!='CRASH']

for build in ('ZB','ZG','ZA'):
    for name, ending in [('check10','PROBLEMS 0'),('scope','problems 0'),('war','wrong: 0'),('warmd','wrong: 0')]:
        check(report(build,name).strip().endswith(ending),build,name,'failed')
    smoke = report(build,'smoke')
    check('countries 231 crashed [] bad numbers []' in smoke,build,'smoke')
    print(build,smoke.splitlines()[:2])
    for name in ['all','allmd','long']+(['allwar','allwarmd'] if build=='ZG' else []):
        records = rows(build,name,8 if name=='long' else 231)
        unknown, warnings = Counter(), Counter()
        for tag,_,bad,u,w,*_ in records:
            unknown.update(u.keys())
            warnings.update(w.keys())
            if bad:print('Review',build,name,tag,bad)
            check(not (bad.keys()-{'count drift'}),build,name,tag,bad)
        print(build,name,len(records),'countries, simulator gaps',dict(unknown),'warnings',dict(warnings))
    for name in ['prices','pricesmd']:
        text = report(build,name)
        check('laws bought' in text and 'ERROR' not in text and 'WRONG PRICE' not in text,build,name,'price errors')
        print(build,name,text.split('per move')[0].strip())

for name in ['up14','up13','up12','up11','up10','legacy']+(['up06'] if Path('v06/MD_Auto_Economy').is_dir() else []):
    for row in rows('ZB',name,8):
        check(row[2]==160 and not (row[7].keys()-{'count drift'}),name,row)
        if row[7]:print('Review',name,row[0],row[7])
        if name=='legacy':check(len(row[9])==1,name,row[0],'upgrade count')

for name in ['off','offmd']:
    for tag,result in rows('ZB',name,24):
        check(result=='same',name,tag,result)
check(dict(rows('ZB','pause',12))==dict(rows('TB','pause',12)),'Changed pause results')
for name in ['features','featuresmd']:
    check('payment isolation verified' in report('ZB',name),name,'failed')
for name in ['late','dry','bk','mercosur','cw']:
    text=report('ZB',name)
    check('ERROR' not in text and "'ERR'" not in text,name,'simulator exception')
    print(name,text.splitlines()[:1])
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print('All required reports present. Review queue drift, simulator gaps, CWTools differences and economic results.')
