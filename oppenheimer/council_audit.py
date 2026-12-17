"""Offline cross-branch evidence audits. No model or task scripts are executed."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import time

from .dependence import FOUNDING_MEMBERS

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ('11', '29', '47')


class Mismatch(ValueError):
    pass


def check(value, expected, label):
    if value != expected:
        raise Mismatch(f'{label}: got {value}, expected {expected}')


def table(text):
    return {parts[0]: parts[1:] for line in text.splitlines() if line.startswith('|')
            and (parts := [s.strip() for s in line.strip('|').split('|')])}


def cajal(d):
    check(sorted(r['seed'] for r in d), list(range(237, 261)), 'boards')
    result = {}
    for key, counts in zip(('clean','invert','restore_switch','restore_emission','pause'),
                           ((937,1041),(61,165),(937,1041),(249,353),(2,1100))):
        result[key] = [sum(r['arms'][key].get(k+'.exact', 0) for r in d)
                       for k in ('finish','switch','same')]
        check(result[key], [*counts,2198], key)
    return result


def chomsky(d):
    rows = table(d)
    routes = {}
    for key, expected in [('Plain',[1]*6), ('Rider',[16,16]+[1]*4),
                          ('Read gain',[16,16]+[2]*4), ('Swap mapping',[16,16]+[2]*4)]:
        routes[key] = list(map(int, rows[key]))
        check(routes[key], expected, key)
    steps = [list(map(float,rows[k])) for k in ('0.84','1','1.16')]
    check(all(0 < a < c and e < b < 0 for (a,b),(c,e) in zip(steps,steps[1:])),
          True, 'opposing directions')
    return dict(routes=routes, steering=steps)


def darwin(d):
    check(sorted(d), list(SEEDS), 'founders')
    totals = {}
    for arm, expected in [('live',[384,384,192,0]),('fixed',[384,384,384,0]),
                          ('mismatch',[384,288])]:
        totals[arm] = [sum(r[arm][k] for r in d.values())
                       for k in ('n','correct','tests','collateral')[:len(expected)]]
        check(totals[arm], expected, arm)
    return totals


def einstein(d):
    changes = {}
    for reader, seeds in [('ring','123'), ('drum','157')]:
        check(sorted(d[reader]), list(seeds), reader)
        for seed in seeds:
            arms = d[reader][seed]['arms']
            delta = [arms['activity'][k]-arms['scalar'][k]
                     for k in ('mae','strength_gap','ordered')]
            changes[reader+seed] = delta
            error, gap, order = delta
            if reader == 'ring':
                check(abs(error) <= 1e-8, True, 'ring error')
            else:
                check([error < 0, gap < 0, order < 0], [seed=='1',True,True], reader+seed)
    return changes


def gauss(d):
    check(sorted(d), list(SEEDS), 'founders')
    scores = {}
    for seed, borderline in zip(SEEDS,(159,157,157)):
        scores[seed] = {}
        for key, target in [('live',160),('fixed',160),('swap',80),('edge',borderline)]:
            arm = d[seed][key]
            matrix = arm['confusion']
            check([len(r) for r in matrix], [4]*4, 'shape')
            check(sum(map(sum,matrix)),160,'worlds')
            score = sum(r[i] for i,r in enumerate(matrix))
            check([score,arm['correct']], [target,target], seed+key)
            scores[seed][key] = score
    return scores


def mendel(d):
    b = d['bud']
    check([b[k] for k in ('intent','board_intent','rider_full','plain_full','straight_intent')],
          [64,64,64,0,16], 'round trips')
    check(b['changed_of_32'], {'food.away':32,'hunter.away':32,'bud.stride':0,
          'copy.distance':0,'dock.reach':0,'fire.gain':0}, 'wiring')
    return b


def mozart(d):
    check(sorted((r['seed'],r['density']) for r in d),
          list(product((11,29,47),(.5,1,2,3))), 'grid')
    gaps, caught, written = {}, 0, 0
    for row in d:
        g = row['geometry']
        if row['density'] == .5:
            gaps[row['seed']] = 1+max(i for i in range(1,17) if not g[str(i)]['exact'])
        if (row['seed'],row['density']) == (11,1):
            check([g['4']['caught'],g['4']['outputs']], [2,1], 'merged write')
        for k in ('alternating','grouped'):
            caught += g[k]['caught']
            written += g[k]['outputs']
            check([g[k]['exact'],len(g[k]['runs'])], [1,12], k)
    check([gaps,caught,written], [{11:5,29:4,47:6},288,288], 'tap controls')
    return dict(gaps=gaps,caught=caught,written=written)


def oppenheimer(d):
    check(d['gap_gain'], .05, 'gain')
    check(sorted(r['seed'] for r in d['runs']), [4050,4051,4052], 'materials')
    totals = [0]*3
    for row in d['runs']:
        frames = row['timeline'][7::8]
        check([f['t'] for f in frames], [336,672,1008], 'time')
        check(frames[-1]['denied'], [0]*12, 'capacity')
        for j in range(0,12,3):
            values = [f['active'][j] for f in frames]
            check(values[0] > values[1] > 0 and values[2] > values[1], True, 'cycle')
            totals = [a+b for a,b in zip(totals,values)]
    check(totals, [241,144,603], 'growth')
    return totals


def turing(d):
    rows = table(d)
    rejected = [[],[]]
    count = balanced = 0
    for size in range(13):
        for word in product('()', repeat=size):
            count += 1
            stack = []
            valid = True
            states = [0,0]
            for ch in word:
                if ch == '(':
                    stack.append(ch)
                elif stack:
                    stack.pop()
                else:
                    valid = False
                for i,s in enumerate(states):
                    nxt = s + (1 if ch == '(' else -1)
                    trap = s == 5 or nxt < 0 or (i and ch == ')' and s == 4)
                    states[i] = 5 if trap else nxt
            ok = valid and not stack
            balanced += int(ok)
            for i,s in enumerate(states):
                if s == 0 and not ok:
                    raise Mismatch('false acceptance')
                if ok and s:
                    rejected[i].append(''.join(word))
    check((count,balanced),(8191,197),'enumeration')
    result = {}
    for i,k in enumerate(('Full','Freeze close at four')):
        misses = rejected[i]
        result[k] = [12-i,len(misses)-len(rejected[0]),len(misses),misses[0]]
        check([int(x) for x in rows[k][:3]]+[rows[k][3].strip(chr(96))], result[k], k)
    return result


# A semantic corruption per workstream. No change to source files.
FAULTS = {
    'Cajal': (0,'arms','clean','finish.exact'),
    'Chomsky': ('| Rider | 16 | 16 | 1 |','| Rider | 16 | 16 | 2 |'),
    'Darwin': ('11','live','collateral'),
    'Einstein': ('ring','1','arms','activity','mae'),
    'Gauss': ('11','swap','correct'),
    'Mendel': ('bud','changed_of_32','fire.gain'),
    'Mozart': (0,'geometry','alternating','outputs'),
    'Oppenheimer': ('runs',0,'timeline',7,'active',0),
    'Turing': ('| 41 | 52 |','| 41 | 51 |'),
}


def damage(data, path):
    if isinstance(data,str):
        check(data.count(path[0]),1,'fault site')
        return data.replace(*path)
    result = dest = deepcopy(data)
    for k in path[:-1]:
        dest = dest[k]
    dest[path[-1]] += 1
    return result


def audit(member, data):
    fn = globals()[member.lower()]
    measured = fn(data)
    broken = damage(data, FAULTS[member])
    try:
        fn(broken)
    except Mismatch as error:
        return dict(passed=True, measured=measured, fault_rejected=str(error))
    raise Mismatch('fault passed')


def failures(verdicts):
    return sorted(m for m in set(FOUNDING_MEMBERS) | set(verdicts)
                  if m not in FOUNDING_MEMBERS or verdicts.get(m, {}).get('passed') is not True)


def run():
    start = time.monotonic()
    sources = json.loads(Path(__file__).with_name('sources.json').read_text())
    check(sorted(sources),sorted(FOUNDING_MEMBERS),'roster')
    results = {}
    for member in FOUNDING_MEMBERS:
        rev,path = sources[member]
        try:
            raw = subprocess.check_output(['git','--no-lazy-fetch','cat-file','blob',rev+':'+path],
                                          cwd=ROOT, timeout=max(.01,60-(time.monotonic()-start)),
                                          stderr=subprocess.DEVNULL).decode('utf-8-sig')
            data = json.loads(raw) if path.endswith('.json') else raw
            results[member] = audit(member,data)
        except (ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as e:
            results[member] = dict(passed=False, error=str(e))
    for member in FOUNDING_MEMBERS:
        partial = results.copy()
        del partial[member]
        check(failures(partial), sorted(set(failures(results))|{member}), 'drop '+member)
    if time.monotonic()-start > 60:
        raise TimeoutError('slate budget')
    return dict(results=results, failed=failures(results), dropped_checked=len(FOUNDING_MEMBERS))


if __name__ == '__main__':
    receipt = run()
    print(json.dumps(receipt, indent=2, allow_nan=False))
    raise SystemExit(bool(receipt['failed']))
