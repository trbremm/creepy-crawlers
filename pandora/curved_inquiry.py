"""Curved inquiry. Run python -m pandora.curved_inquiry 11 29 47."""
import json
import subprocess
import sys
from mendel import cajal, curved_inquiry
from .cajal_school import ROOT, WORKER, SEEDS, digest
from .question_buds import BOOK, score


def run(board, jobs):
    curved_inquiry.validate(board)
    files = ['pandora/curved_inquiry.mjs', 'pandora/question_buds.mjs',
             'volumes/curved_inquiry.mjs', 'volumes/cajal_stop.mjs', 'volumes/voice.mjs']
    cmd = ['node', '--permission', *['--allow-fs-read='+f for f in files],
           '--input-type=module', '-e', WORKER.replace('pandora/cajal_school.mjs', files[0])]
    data = dict(board=board, jobs=[dict(book=BOOK, repeat=True, **job) for job in jobs])
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(data).encode()))
    assert not result['attempts']
    for job, out in zip(jobs, result['results'], strict=True):
        if 'saved' in job:
            assert out['state'] == job['saved']
    return result['results']


def experiment(seed, lessons=24000, cone=25, forks=31):
    board = curved_inquiry.grow(curved_inquiry.write(seed,cone,forks))
    state = run(board, [dict(lessons=lessons)])[0]['state']
    by_lesson = forks > 31
    def times_of(s):
        return s['episodes'] if by_lesson else [r[0] for r in s['births']]
    times = times_of(state)
    arms = dict(root=dict(root=True), fixed=dict(fixed=True),
                sham=dict(byLesson=by_lesson, schedule=times, donors=state['births']), rigid=dict(straight=True))
    trained = run(board, [dict(lessons=lessons, opts=o) for o in arms.values()])
    controls = {k:v['state'] for k, v in zip(arms, trained)}
    assert times_of(controls['sham']) == times
    assert len(controls['root']['nodes']) == 1
    assert [r[2:] for r in controls['sham']['births']] == [r[2:] for r in state['births']]
    rested = json.loads(json.dumps(state))
    for node in rested['nodes']:
        node['angle'] = node['rest']
    jobs = dict(live=dict(saved=state), straight=dict(saved=state, opts=dict(straight=True)),
                flat=dict(saved=state, opts=dict(flat=True)), deaf=dict(saved=state, cut=dict(deaf=True)),
                rested=dict(saved=rested), noise=dict(saved=state, noise=.03))
    jobs.update({k:dict(saved=s) for k,s in controls.items()})
    results = run(board, list(jobs.values()))
    assert run(board, [jobs['live']])[0] == results[0]
    paths = [r[0] for r in results[0]['rows']]
    swapped = run(board, [dict(saved=state, schedules=paths[i:]+paths[:i]) for i in range(8)])
    assert swapped[0] == results[0]
    return dict(seed=seed, cone=cone, capacity=forks, audits={k:r['audit'] for k,r in zip(jobs,results)}, lessons=lessons, digest=digest({k:v for k,v in state.items() if k != 'episodes'}), births=state['births'],
                sham_changes=sum(a[1]!=b[1] for a,b in zip(state['births'],controls['sham']['births'])),
                rest=[n['rest'] for n in state['nodes'] if 'children' in n],
                scores={k:score(r['rows'],BOOK) for k,r in zip(jobs,results)},
                rows={k:r['rows'] for k,r in zip(jobs,results)},
                yoked=[sum(i==a for i,(_,a) in enumerate(r['rows'])) for r in swapped])


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--forks", type=int, default=31)
    parser.add_argument("--cone", type=int, default=25)
    parser.add_argument("seeds", nargs="*", type=int)
    args = parser.parse_args()
    for seed in args.seeds or SEEDS:
        print(json.dumps(experiment(seed,cone=args.cone, forks=args.forks), allow_nan=False),flush=True)
