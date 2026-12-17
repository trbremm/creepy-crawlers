"""One differential reading per specimen on a disconnected Kraken bench."""
from pathlib import Path
import hashlib
import json
import random
import subprocess
from mendel import cajal

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'cajal'


def fixtures():
    return json.loads((LAB/'river-taps.json').read_bytes())


def trials(seed, second):
    rng = random.Random(89000+seed+1000*second)
    data = []
    for block, item in enumerate(fixtures()):
        for blind, starts in [(False, range(24)), (True, range(48, 56))]:
            part = []
            for n in starts:
                for tap in item['panel'][n+(8 if blind else 24)*second]:
                    part.append(dict(label=int(tap['source']==5), motor=(block+second)%2,
                                     blind=blind, **tap))
            rng.shuffle(part)
            data.extend(part)
    return data


def run(pupil, jobs, second):
    board = cajal.grow(pupil['genome'])
    if hashlib.sha256(cajal.canonical(board).encode()).hexdigest()!=pupil['board_sha256']:
        raise ValueError('Different Cajal board')
    data = trials(pupil['genome']['seed'], second)
    args = dict(board=board, trained=pupil['trained'], trials=data, jobs=jobs)
    files = ['cajal/river-reader.mjs','volumes/cajal.mjs','volumes/voice.mjs']
    cmd = ['node','--permission', *['--allow-fs-read='+p for p in files], files[0]]
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(args).encode()))
    report = {}
    for key, job in jobs.items():
        rows = out[key]['rows']
        blocks = []
        for start in range(0,len(data),64):
            correct = taps = early = 0
            for n in range(start,start+64):
                t = data[n]
                socket,tap,voltage,answer,reward = rows[n]
                ok = answer==t['label']
                expected = job.get('force',int(socket==t['motor']))
                credit = 0 if t['blind'] or job.get('freeze') else (1 if ok else -1)
                if tap!=expected or reward!=credit or voltage!=-job['gain']*t[job.get('test',job['mode']) if t['blind'] else job['mode']][tap]:
                    raise ValueError('Inconsistent bench row')
                if t['blind']:
                    correct += ok
                    taps += tap
                elif n-start<16:
                    early += tap
            blocks.append(dict(correct=correct, motor=taps, first16=early))
        report[key]=dict(blocks=blocks, digest=hashlib.sha256(cajal.canonical(rows).encode()).hexdigest())
    if out.get('restart')!=out.get('adaptive'):
        raise ValueError('Restart changed the experiment')
    return report


def bench(second=False):
    arms = dict(adaptive={}, restart=dict(restart=True), frozen=dict(freeze=True),
                locked=dict(lock=True), deaf=dict(deaf=True), motor=dict(force=1),
                lateral=dict(force=0), twice=dict(gain=2), equal=dict(mode='equal'),
                pool=dict(mode='pool'), scaled=dict(gain=50), flipped=dict(gain=-50),
                scaled_motor=dict(gain=50,force=1), flipped_motor=dict(gain=-50,force=1),
                positive=dict(gain=-1), calibrated_locked=dict(gain=-50,lock=True),
                calibrated_equal=dict(gain=-50,mode='equal'),
                calibrated_pool=dict(gain=-50,mode='equal',test='pool'),
                calibrated_swap=dict(gain=-50,mode='equal',test='swap'))
    jobs = {k:{'gain':1,'mode':'open',**v} for k,v in arms.items()}
    source = json.loads((LAB/'river-pupils.json').read_bytes())
    reports = [run(p,jobs,second) for p in source['pupils']]
    totals = {k:{field:sum(b[field] for r in reports for b in r[k]['blocks'])
                 for field in ('correct','motor','first16')} for k in jobs}
    return dict(cases=288,totals=totals,by_seed=reports)


if __name__=='__main__':
    print(json.dumps(dict(first=bench(),second=bench(True)),indent=2))
