"""Run python -m pandora.question_buds. No solver enters the volume."""
import json
from itertools import combinations, permutations
import subprocess
from mendel import cajal
from .cajal_school import ROOT, WORKER, SEEDS, digest

BOOK = '0000 0001 0100 0110 1000 1010 1001 1101'.split()


def batch(board, book, jobs):
    cajal.say_back(board)
    files = ['pandora/question_buds.mjs', 'volumes/cajal_stop.mjs', 'volumes/voice.mjs']
    cmd = ['node', '--permission', *['--allow-fs-read='+f for f in files],
           '--input-type=module', '-e', WORKER.replace('pandora/cajal_school.mjs', files[0])]
    data = dict(board=board, jobs=[dict(job, book=book) for job in jobs])
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(data).encode()))
    assert not result['attempts']
    for job, out in zip(jobs, result['results'], strict=True):
        if 'saved' in job:
            assert out['state']['weights'] == job['saved']['weights']
    return result['results']


def score(rows, book):
    correct = touches = 0
    histories = {}
    for i, (path, report) in enumerate(rows):
        correct += report == i
        touches += len(path)
        key = ()
        for a in path:
            histories.setdefault(key, set()).add(a)
            key += ((a, book[i][a]),)
    # Both siblings must ask different, informative questions on the same prefix.
    forks = []
    for key, actions in histories.items():
        children = [key+((a, bit),) for a in actions for bit in '01']
        if len(actions) != 1 or any(len(histories.get(c, ())) != 1 for c in children):
            continue
        left, right = [next(iter(histories[c])) for c in children]
        if left == right:
            continue
        if all(len({w[q] for w in book if all(w[p] == b for p, b in c)}) == 2
               for c, q in zip(children, (left, right))):
            forks.append(key)
    chain = any(k and k[:-1] in forks for k in forks)
    return dict(correct=correct, touches=touches, net=round((correct-.12*touches)/8, 4),
                forks=len(forks), chain=chain)


def school(seed, shift, revisit=False, *, ordered=None, audit=None):
    board = cajal.grow(cajal.branching(seed))
    book = [w[shift:]+w[:shift] for w in BOOK]
    if shift == -1:
        book = [BOOK[i][::-1].translate(str.maketrans('01','10')) for i in [3,0,6,2,7,5,1,4]]
    if ordered is not None:
        book = ordered
    state = batch(board, book, [dict(lessons=24000, repeat=revisit)])[0]['state']
    live, noisy, repeat, deaf, naive = batch(board, book, [
        dict(saved=state, repeat=revisit), dict(saved=state, repeat=revisit, noise=.03), dict(saved=state, repeat=True),
        dict(saved=state, repeat=revisit, cut=dict(deaf=True)), dict(repeat=revisit)])
    rows = live['rows']
    paths = [r[0] for r in rows]
    again, *controls = batch(board, book, [dict(saved=state, repeat=revisit)] + [
        dict(saved=state, repeat=revisit, schedules=paths[j:]+paths[:j]) for j in range(8)])
    assert again == live and controls[0]['rows'] == rows
    assert all(sum(len(p) for p, _ in arm['rows']) == sum(map(len, paths)) for arm in controls)
    crossed = batch(board, [w[1:]+w[:1] for w in book], [dict(saved=state, repeat=revisit)])[0]
    swapped = None
    if all(len(p) == 3 for p in paths) and score(rows, book)['forks'] == 3:
        forced = []
        for i, (a, b, c) in enumerate(paths):
            other = {p[2] for j, p in enumerate(paths) if p[:2] == [a,b]
                     and book[j][a] == book[i][a] and book[j][b] != book[i][b]}
            assert len(other) == 1 and c not in other
            forced.append([a,b,other.pop()])
        counter = batch(board, book, [dict(saved=state, repeat=revisit, schedules=forced)])[0]
        if audit is not None:
            audit.update(substitution=counter['rows'])
        swapped = sum(i == report for i, (_, report) in enumerate(counter['rows']))
    return dict(swapped=swapped, crossed=sum(i == r for i, (_, r) in enumerate(crossed['rows'])),
                seed=seed, shift=shift, revisit=revisit, checkpoint=digest(state), rows=rows,
                live=score(rows, book), noisy=score(noisy['rows'], book),
                repeat=score(repeat['rows'], book), deaf=score(deaf['rows'], book),
                naive=score(naive['rows'], book),
                yoked=[score(a['rows'], book)['correct'] for a in controls])


def stop_value(words, order):
    # Total points on this equally weighted subset. One guess is always possible.
    if not order or len(words) < 2:
        return int(bool(words))
    return max(1, sum(stop_value([w for w in words if w[order[0]] == b], order[1:])
                      for b in '01') - .12*len(words))


if __name__ == '__main__':
    import sys
    fixture = [([0, 1, 3], 0), ([0, 1, 3], 1), ([0, 1, 2], 2), ([0, 1, 2], 3),
               ([0, 3, 2], 4), ([0, 3, 2], 5), ([0, 3, 1], 6), ([0, 3, 1], 7)]
    assert score(fixture, BOOK)['chain']
    assert not score([([0, 1, 2, 3], i) for i in range(8)], BOOK)['chain']
    print('fixed-order stop', max(stop_value(BOOK, o) for o in permutations(range(4)))/8)

    for n in range(5):
        best = max(len({tuple(w[i] for i in subset) for w in BOOK})
                   for subset in combinations(range(4), n))
        print('fixed', n, best, best/8-.12*n, flush=True)
    if '--confirm' in sys.argv:
        for seed in (83, 101, 137):
            print(json.dumps(school(seed, -1, True)), flush=True)
        sys.exit()
    for shift in (0, 1):
        for seed in SEEDS:
            print(json.dumps(school(seed, shift, '--revisit' in sys.argv)), flush=True)
