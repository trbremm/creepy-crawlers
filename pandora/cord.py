"""Paired Compass trials with a persistent sensory and motor return."""
import json
import subprocess
from mendel import hemispheres
from .hemispheres import worker,trial,ROOT
from .compass import practice


def study():
    board=hemispheres.grow(hemispheres.cord())
    return dict(board=board,practice=[practice(board['body'],k) for k in ('yin','yang')])


def run(controls=False,material=False,asymmetry=False,lag=False):
    config=study()
    probe=subprocess.check_output(['node','pandora/cord.mjs'],cwd=ROOT,
                                  input=json.dumps(config['board']).encode())
    if not controls and not material and not asymmetry and not lag:
        yield json.loads(probe)
    arms=('live','silent','split','noUp','noDown','swap')
    if controls:
        arms=('reset','freeze')
    if material:
        arms=('still','elastic')
    if asymmetry:
        arms=('offset','offset+reverse','offset+reverse+swap')
    if lag:
        arms=('lag','lag+reverse')
    with worker() as call:
        for body in ('yin','yang'):
            for seed in (71,83,97):
                for condition in arms:
                    yield trial(call,config,body,seed,'rebid+'+condition,frames=220)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--phase',action='store_true')
    parser.add_argument('--controls',action='store_true')
    parser.add_argument('--material',action='store_true')
    parser.add_argument('--asymmetry',action='store_true')
    parser.add_argument('--lag',action='store_true')
    args=parser.parse_args()
    if args.phase:
        subprocess.run(['node','pandora/cord_phase.mjs'],cwd=ROOT,check=True,
                       input=json.dumps(hemispheres.grow(hemispheres.cord())).encode())
    else:
        for row in run(args.controls,args.material,args.asymmetry,args.lag):
            print(json.dumps(row,separators=(',',':')),flush=True)
