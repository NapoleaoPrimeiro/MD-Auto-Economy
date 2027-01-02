"""Summarize complete matched eight-year cmp4 results and reject missing pairs."""
import collections
import json
import math
from pathlib import Path
import statistics
import sys

SEEDS = range(971, 977)
TAGS = {
    'G': 'AST CHI CZE GRE ITA JAP KAZ PER SOV SWE UKR UZB',
    'A': 'AST BRA CHI CZE ENG FRA GER GRE ITA JAP KAZ KOR PER SOV SWE TUR UKR UZB',
    'B': 'ARM AST BOS BRA CHI CZE ENG GEO GRE IRQ ITA JAP KAZ KYR NIG NKO NRY PER POL POR SAU SIA SOV SWE SYR UKR UZB VEN',
}

def compare(goal, paths):
    tags = TAGS[goal].split()
    builds = ['T'+goal, 'Z'+goal]
    games = {}
    for path in paths:
        for line in Path(path).read_text().splitlines():
            row = json.loads(line)
            key = row['m'], row['t'], row['s']
            if key in games or row.get('err') or row.get('bad') or len(row.get('Y', [])) != 9:
                raise ValueError((key, 'duplicate or invalid game', row.get('err'), row.get('bad')))
            games[key] = row
    expected = {(b,t,s) for b in builds for t in tags for s in SEEDS}
    if expected != games.keys():
        raise ValueError(('wrong games', sorted(expected ^ games.keys())[:10]))

    totals = collections.defaultdict(collections.Counter)
    means = {}
    for tag in tags:
        changes = []
        for seed in SEEDS:
            old, new = [games[b,tag,seed] for b in builds]
            changes.append(100*math.log(new['Y'][-1][0]/old['Y'][-1][0]))
            for row in (old,new):
                bk = row['bk']
                t = totals[row['m']]
                t.update(bk)
                t['games'] += int(bk.get('started',0)>0)
                if bk.get('defaults') or bk.get('started',0)!=bk.get('ended',0):
                    print('Review',row['m'],tag,seed,bk)
        means[tag] = statistics.mean(changes)
    avg = statistics.mean(means.values())
    se = statistics.stdev(means.values())/math.sqrt(len(tags))
    print(f'{goal}  {len(games)//2} pairs in {len(tags)} countries, mean log GDP change {avg:+.2f}%, SE {se:.2f} points')
    for b in builds:
        t=totals[b]
        print(b, t['games'], 'games with warnings,',t['started'],'episodes,',t['days'],'days,',t['defaults'],'defaults')
    print(' '.join(f'{k} {v:+.1f}' for k,v in sorted(means.items(), key=lambda item:item[1])))

if __name__ == '__main__':
    compare(sys.argv[1], sys.argv[2:])
