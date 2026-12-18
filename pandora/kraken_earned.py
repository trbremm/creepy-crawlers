"""Run python -B -m pandora.kraken_earned NEW_DIRECTORY [--pilot]."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from .kraken_routes import run, ROOT
from mendel import cajal


def pupil(folder, i, pilot=False, exam=False, transfer=False, cross=False, swap=False):
    seed=(101,211,307)[i]
    board=cajal.grow(cajal.branching(seed))
    cajal.say_back(board)
    data=dict(board=board, rate=i+1, world=(-1 if i==1 else 1), pilot=pilot,
              lessons=128, exam=exam)
    if swap:
        donor=json.loads((folder/f'school{(i+1)%3}.json').read_bytes())
        data['map']=[h[-1][1] for h in donor['history']]
    if cross:
        data["cross"] = True
    if transfer:
        data["transfer"] = transfer
    if exam:
        donor=json.loads((folder/f'school{(i+1)%3}.json').read_bytes())
        data['donor']=donor['peak']
    (folder/f'pupil{i}.json').write_text(json.dumps(data,allow_nan=False))
    run(folder,'earned',i)


def start(folder, pilot):
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(ROOT/'kraken/results/routes-v1/genome.json',folder/'genome.json')
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i:pupil(folder,i,pilot),range(3)))
        if not pilot:
            list(pool.map(lambda i:pupil(folder,i,exam=True),range(3)))
            from .kraken_earned_scores import report
            report(folder)
            practice(folder)
            transfer_test(folder)
            smooth(folder)
            cross_test(folder)
            swap_test(folder)


def swap_test(folder):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i:pupil(folder, i, swap=True), range(3)))


def cross_test(folder):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i:pupil(folder, i, cross=True), range(3)))


def smooth(folder):
    from .kraken_earned_scores import report
    subprocess.run(['node', 'kraken/earned_replay.mjs', folder, 'slow'], cwd=ROOT, check=True)
    report(folder/'slow')
    transfer_test(folder, 'slow')


def transfer_test(folder, mode=True):
    from .kraken_earned_scores import report
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i:pupil(folder, i, exam=True, transfer=mode), range(3)))
    report(folder, transfer=mode)


def practice(folder):
    from .kraken_earned_scores import report
    subprocess.run(['node', 'kraken/earned_replay.mjs', folder], cwd=ROOT, check=True)
    return report(folder/'practice')


if __name__=='__main__':
    start(Path(sys.argv[1]).resolve(),'--pilot' in sys.argv)
