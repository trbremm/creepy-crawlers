"""Run offline gland controls or replay local Chronos traces on fixed inputs."""
import json
from pathlib import Path
import subprocess
from mendel import value
from .bolt_trial import experience
from .chronos import ROOT


def bench(paths=()):
    board=value.grow(value.write('bolt-gland'))
    traces={}
    for i,path in enumerate(paths):
        with path.open(encoding='utf8') as f:
            traces[str(i)]=[r['sample'] for line in f if line.endswith('\n')
                            for r in [json.loads(line)] if r['event']=='sample']
    data=dict(board=board,experience=experience(board),traces=traces)
    return json.loads(subprocess.check_output(
        ['node',str(ROOT/'pandora/chronos_gland.mjs')],input=json.dumps(data).encode()))


if __name__=='__main__':
    import sys
    print('Each triplet gives ask count, second ask frame and action differences from live')
    for name,row in bench(map(Path,sys.argv[1:])).items():
        print(name,round(row['gain'],4),{k:list(v.values()) for k,v in row['metrics'].items()})
