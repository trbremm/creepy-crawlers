"""Offline gate school and examiner. Run python -m pandora.turing_gate."""
import json
import subprocess
from mendel import turing_gate as dna
from .seam_school import ROOT, partition, cases, batch, score, session, dna as base

LAB = ROOT / 'ouroboros/seam-school/learn'
FILES = ['pandora/turing_gate.mjs', 'volumes/turing_gate.mjs',
         'volumes/return_seams.mjs', 'volumes/voice.mjs']


def call(seed, interrupted=False, **data):
    board = dna.grow((dna.interrupted if interrupted else dna.write)(seed))
    cmd = ['node', '--permission', *['--allow-fs-read='+p for p in FILES], FILES[0]]
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=180,
        input=json.dumps(dict(board=board, **data), allow_nan=False).encode()))


def study(seed, dest=LAB):
    train, test = partition(seed)
    lessons = [dict(e, delay=i % 2) for i, e in enumerate(batch(train, True))]
    active = call(seed, lessons=lessons)
    scrambled = call(seed, lessons=lessons, arm='scramble')
    naive = call(seed, lessons=lessons, arm='fit', weights=[0]*4)
    switched = base.write(seed, True)
    switch = session(switched, lessons, mode='dense')['saved']
    dest.mkdir(exist_ok=True, parents=True)
    file = dest / f'{seed}.json'
    file.write_text(json.dumps(active, separators=(',', ':'))+'\n')
    assert json.loads(file.read_text()) == active
    results = dict(active=active['weights'], scrambled=scrambled['weights'], exams=[])
    for depth, delay in [(2, 0), (2, 1), (2, 2), (3, 0)]:
        rows = test if depth == 2 else cases(3)
        packets = [dict(e, delay=delay) for e in batch(rows)]
        out = call(seed, state=active, episodes=packets)

        def whole(replies):
            return score(rows, replies)['whole']

        record = dict(depth=depth, delay=delay, n=len(rows))
        for key in ['replies', 'frozen', 'graft', 'replay']:
            record[key] = whole([e[key] for e in out])
        record['donor_hits'] = sum(e['graft'] == donor['answers'] and
                                   donor['answers'] != row['answers'] and e['replies'] != e['graft']
                                   for e, row, donor in zip(out, rows, rows[1:]+rows[:1]))
        record['changed'] = sum(e['replies'] != e['graft'] for e in out)
        record['different'] = sum(e['different'] for e in out)
        record['events'] = list(map(sum, zip(*(e['events'] for e in out))))
        for name, state in [('naive', naive), ('scrambled', scrambled)]:
            record[name] = whole([e['replies'] for e in call(seed,state=state,episodes=packets)])
        record['switch'] = whole(session(switched, packets, switch)['results'])
        results['exams'].append(record)
    # Reopen between returns in a separate Node process.
    first = call(seed, arm='resume', saved=active['saved'], weights=active['weights'],
                 episodes=[dict(batch(test)[0], count=1, delay=0)])
    second = call(seed, arm='resume', saved=first['saved'], weights=active['weights'],
                  episodes=[dict(reset=False, observations=[], count=1, delay=0)])
    full = call(seed, arm='resume', saved=active['saved'], weights=active['weights'],
                episodes=[dict(batch(test)[0], delay=0)])
    assert first['replies']+second['replies'] == full['replies']
    assert second['saved'] == full['saved']
    return results


if __name__ == '__main__':
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        seeds = [11, 29, 47]
        data = dict(zip(seeds, pool.map(study, seeds)))
    (LAB/'results.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps(data))
