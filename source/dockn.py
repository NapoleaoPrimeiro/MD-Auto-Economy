"""Count actual military factories and dockyards in matched eight-year army runs."""
from multiprocessing import Pool
import os
from statistics import mean

import cmp4
import focusx
import warm
import world


def play(args):
    tag, seed, build = args
    step = world.World.step_week
    counts = {}

    def capture(w, *a, **kwargs):
        result = step(w, *a, **kwargs)
        counts['world'] = w
        return result

    world.World.step_week = capture
    row = cmp4.one((build, build+':panel:adv:data/mi.json', tag, seed, 8, True))
    if row.get('bad') or 'err' in row:
        raise ValueError(row)
    states = counts['world'].main.ex['states']
    def total(name):
        return sum(state.ex['b'].get(name, 0) for state in states)
    return tag, seed, build, total('arms_factory'), total('dockyard'), row['Y'][-1][0]


if __name__ == '__main__':
    tags = ('BRA', 'ITA', 'JAP')
    builds = ('TA','ZA')
    warm.warm(mods=tuple(focusx.SP+f'build/{b}/MD_Auto_Economy' for b in builds))
    jobs = [(t, s, b) for t in tags for s in range(971, 977) for b in builds]
    with Pool(int(os.environ.get('MDAE_JOBS','2')), maxtasksperchild=1) as pool:
        runs = list(pool.imap_unordered(play, jobs))
    for row in sorted(runs):
        print(*row)
    for t in tags:
        for b in builds:
            sample = [r for r in runs if r[0]==t and r[2]==b]
            print(t,b,'mean arms',round(mean(r[3] for r in sample),2),
                  'mean dockyards',round(mean(r[4] for r in sample),2))
