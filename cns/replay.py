"""Fixed replay of frozen meadow cells. Run python cns/replay.py from repo root."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'decide'))
from choose import Cell


def fixture(arm):
    data = subprocess.check_output(
        ['node', '-e', "console.log(JSON.stringify(require('./sense.cjs').cases()))"],
        cwd=HERE)
    cases = {c['id']: c for c in json.loads(data)}
    for key, case in cases.items():
        t = case['tapTick']
        if t is None or t < 30:
            continue
        events = case[arm]
        quiet = cases[key.removesuffix('/tap') + '/quiet'][arm]
        if sum(events) == sum(events[t:t+3]) == 1 and not any(quiet):
            return key, events.index(1), events, quiet
    raise ValueError('No clean pair')


def command(flee, rest, approach=1, escape=-1):
    return (1-rest)*((1-flee)*approach + flee*escape)


def run(seed, t, events, quiet, width=1, direct=False):
    # quiet, fed, hungry, tired, scared hungry, reset, prior only
    labels = ['quiet', 'fed', 'hungry', 'tired', 'prior', 'reset', 'priorOnly']
    n = len(labels)
    hold = Cell(f'hold_d97_avg_s{seed}', n, pair=True)
    gates = [Cell(f'gate_{name}_es_v2_s{seed}', n) for name in ('flee','rest')]
    needs = np.array([[0,0],[0,0],[1,0],[0,1],[1,0],[1,0],[1,0]])
    fear = np.zeros(n)
    out = np.zeros((n,2))
    rows = {}
    for i in range(t+21):
        # Substitute an identical quiet-history hold output and state trajectory
        # for the reset lane only. Its downstream gates retain their own history.
        if i >= t:
            fear[5] = fear[2]
        flee, rest = np.clip(out.T, 0, 1)
        drive = command(flee, rest)
        np.testing.assert_allclose(command(flee, rest, -1, 1), -drive)
        assert not command(flee, rest, 0, 0).any()
        if i >= t-21:
            rows[i-t] = {k: np.round(v, 6).tolist() for k,v in zip(
                labels, np.stack([fear,flee,rest,drive], axis=1))}
        fields = np.stack([needs, np.stack([fear,np.zeros(n)],axis=1)],axis=1)
        out = np.stack([gate.step(fields)[:,0] for gate in gates],axis=1)
        cue = np.full(n, .35*max(events[max(0,i-width+1):i+1]))
        cue[[0,6]] = .35*quiet[i]
        if i == t-20:
            cue[4:] = 1
        fear = cue if direct else np.clip(hold.step(np.stack([cue,np.zeros(n)],axis=1)[:,None])[:,0],0,1.5)
    return rows


if __name__ == '__main__':
    arm = sys.argv[1] if len(sys.argv)>1 else 'raw'
    key,t,events,quiet = fixture(arm)
    report = {}
    for name, width, direct in [('hold1',1,False), ('direct1',1,True),
                                ('direct5',5,True), ('hold5',5,False)]:
        runs = [run(s,t,events,quiet,width,direct) for s in (1,2,3)]
        report[name] = runs
        for seed,r in enumerate(runs,1):
            print(name,seed,'fed/hungry flee',r[5]['fed'][1],r[5]['hungry'][1],
                  'fed peak',max(r[i]['fed'][1] for i in range(1,21)))
    result = dict(arm=arm,case=key,tick=t,columns=['fear','flee','rest','drive'],runs=report)
    (HERE/f'trace-{arm}.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
