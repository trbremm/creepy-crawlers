"""Motion from ordered exposures. All scene coordinates stay with the examiner."""
from base64 import b64encode
import json
from pathlib import Path
import subprocess
import numpy as np
from mendel import escher_track
from .escher_field import ROOT, FIELD, read_png
from .escher_school import node_env

FILES = ['pandora/escher_track.mjs','volumes/escher_track.mjs','volumes/voice.mjs',
         'volumes/development.mjs','volumes/shared_picture.mjs','volumes/escher.mjs']


def observe(gene,frames,saved=None,learn=False,**cut):
    if cut.get('paired') and len(frames)%2:
        raise ValueError('Expected complete exposure pairs')
    board = escher_track.grow(gene)
    seed = gene['motion']['seed']
    picture = json.loads((FIELD/f'{seed}.json').read_bytes())
    if picture['gene']!=gene['picture']:
        raise ValueError('Picture gene mismatch')
    cmd = ['node','--permission',*['--allow-fs-read='+f for f in FILES],FILES[0]]
    packet = dict(board=board,picture=picture['saved'],saved=saved,learn=learn,cut=cut,
                  clips=[b64encode(bytes(frame)).decode() for frame in frames])
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
                      input=json.dumps(packet,allow_nan=False).encode(),timeout=180))


def shift(rgb,xy,wrap=False):
    x,y = xy
    a = np.asarray(rgb,dtype=np.uint8).reshape(80,80,3)
    if wrap:
        return np.roll(a,(y,x),axis=(0,1)).tobytes()
    ix = np.arange(80)
    return a[np.clip(ix-y,0,79)[:,None],np.clip(ix-x,0,79)].tobytes()


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--seed',type=int,choices=[11,29,47],default=11)
    args = parser.parse_args()
    state=json.loads((FIELD.parent/'motion'/f'{args.seed}.json').read_bytes())
    print(json.dumps(observe(state['gene'],[read_png(p) for p in args.paths],
                             state['saved'])['result'],indent=2))
