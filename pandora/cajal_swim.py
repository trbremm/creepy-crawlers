"""Grow independent binary probe circuits for a read-only live microscope."""
import json
import subprocess
from mendel import cajal
from .cajal_river import ROOT


def observers(seeds):
    groups = []
    for seed in seeds:
        boards = [cajal.grow(cajal.adaptive(seed*100+i)) for i in range(8)]
        for board in boards:
            cajal.say_back(board)
        groups.append(dict(seed=seed, boards=boards))
    return groups


def swim(seeds=(11,29,47), angle=0):
    groups = observers(seeds)
    return json.loads(subprocess.check_output(
        ['node', 'cajal/swim.mjs'], cwd=ROOT, input=json.dumps(dict(groups=groups,angle=angle)).encode()))


if __name__ == '__main__':
    import sys
    options = {'first': {}, 'more': dict(seeds=range(61,73)), 'rotate': dict(angle=.37)}
    print(json.dumps(swim(**options[sys.argv[1] if len(sys.argv)>1 else 'first']), separators=(',', ':')))
