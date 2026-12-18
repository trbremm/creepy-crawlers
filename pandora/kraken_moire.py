"""Run with python -B -m pandora.kraken_moire FRESH_DIR"""
from pathlib import Path
import sys
import json
import subprocess
from mendel import cajal


def start(folder):
    folder.mkdir(parents=True,exist_ok=False)
    boards=[]
    for seed in [101,211,307]:
        b=cajal.grow(cajal.branching(seed))
        cajal.say_back(b)
        boards.append(b)
    (folder/'boards.json').write_text(json.dumps(boards))
    def run(name, *args):
        subprocess.run(['node',f'kraken/moire{name}.mjs',folder,*args],check=True)
    run('_first')
    run('')
    run('', 'rewire')
    run('', 'cross')
    run('_swim')
    run('_wild')
    for i in ('0','1','2'):
        run('_reach', i)
        run('_reach', i, 'extend')
        run('_live', i)
        run('_motion_check', i)
    run('_check')


if __name__=='__main__':
    start(Path(sys.argv[1]).resolve())
