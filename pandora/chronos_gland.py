"""Run offline gland controls or replay local Chronos traces on fixed inputs."""
import json
from pathlib import Path
import subprocess
from mendel import value
from .bolt_trial import experience
from .chronos import ROOT


def bench(paths=(), *, rotation=False):
    board=value.grow(value.write('bolt-gland'))
    traces={}
    for i,path in enumerate(paths):
        with path.open(encoding='utf8') as f:
            traces[str(i)]=[r['sample'] for line in f if line.endswith('\n')
                            for r in [json.loads(line)] if r['event']=='sample']
    data=dict(board=board,experience=experience(board),traces=traces)
    script='chronos_rotation.mjs' if rotation else 'chronos_gland.mjs'
    return json.loads(subprocess.check_output(
        ['node',str(ROOT/'pandora'/script)],input=json.dumps(data).encode()))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--rotation',action='store_true')
    parser.add_argument('paths',nargs='*',type=Path)
    args=parser.parse_args()
    result=bench(args.paths,rotation=args.rotation)
    if args.rotation:
        print(json.dumps(result))
        raise SystemExit
    print('Each triplet gives ask count, second ask frame and action differences from live')
    for name,row in result.items():
        print(name,round(row['gain'],4),{k:list(v.values()) for k,v in row['metrics'].items()})
