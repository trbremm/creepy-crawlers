"""Grow a curiosity organ on the existing free-swimmer route."""
import sys
from statistics import correlation, mean
import subprocess
from mendel import cajal
from .kraken_birth import ROOT
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .kraken_forecast import run, save, design

GOAL = "Let's do both! Give him a curiosity gland and see if Cajal can learn to notice changes in the relationships between signals \U0001f57a"
BRIEF = "Test learning progress and two-channel timing."


def grow(out):
    folder = Path(out).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    save(folder, 'request', {**design(GOAL, True), 'operation': 'pandora/kraken_curiosity.py',
         'organ': 'curiosity', 'brief': BRIEF,
         'test': 'Compare late posture and travel to parent and matched local levels.'})
    genome = run('-e', "console.log(JSON.stringify(require('./mendel/kraken_curiosity.cjs').genome))")
    save(folder, 'genome', genome)
    with ThreadPoolExecutor(max_workers=3) as pool:
        def assay(angle):
            return run('kraken/curiosity.mjs', folder / 'genome.json', str(angle))
        angles = [0, .37, -.61, .19, -.48, .82, .296, -.745, .533]
        rows = list(pool.map(assay, angles))
    pairs = [r.pop('samples') for r in rows]
    (folder/'pairs.json').write_text(json.dumps(pairs,separators=(',',':'))+'\n')
    save(folder, 'results', rows)
    investigate(folder)
    survey(folder)
    investigate(folder, "short", 6)
    investigate(folder, "cross", 6)


def survey(folder):
    def record(angle):
        return run('kraken/curiosity.mjs', folder / 'genome.json', str(angle), 'survey')
    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(record, [0, .37, -.61, .19, -.48, .82, .113, -.312, .694]))
    scores = {}
    for i in range(1, 9):
        if i != 5:
            scores[i] = mean(correlation([v[5] for v in tape[250:274]], [v[i] for v in tape[250:274]])
                             for pair in records[:6] for tape in pair)
    arm = max(scores, key=scores.get)
    save(folder, 'selection', dict(scores=scores, arm=arm))
    for name, ix in [('short', 0), ('cross', arm)]:
        pairs = [[[[v[ix],v[5]] for v in tape] for tape in pair] for pair in records]
        (folder/(name+'.json')).write_text(json.dumps(pairs,separators=(',',':'))+'\n')


def investigate(folder, name='pairs', shift=12):
    def assay(seed):
        board = cajal.grow(cajal.paired(seed))
        cajal.say_back(board)
        data = subprocess.check_output(
            ['node', 'cajal/relations.mjs', folder / (name+'.json'), str(shift)], cwd=ROOT,
            input=json.dumps(board).encode())
        return json.loads(data)
    with ThreadPoolExecutor(max_workers=3) as pool:
        save(folder, 'cajal' if name=='pairs' else 'cajal-'+name, list(pool.map(assay, (11, 29, 47))))



def chart():
    boards = [cajal.grow(cajal.paired(seed)) for seed in (11,29,47)]
    data = subprocess.check_output(['node','cajal/lag.mjs'], cwd=ROOT, input=json.dumps(boards).encode())
    (ROOT/'docs/kraken/lag-data.js').write_text('const lagData='+data.decode().strip()+';\n')


if __name__ == '__main__':
    grow(sys.argv[1])
