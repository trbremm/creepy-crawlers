"""Translate two sources independently. Only the mixed pixels reach Escher."""
import argparse
from pathlib import Path
import json
import numpy as np
from .escher_track import FIELD, read_png, shift, observe, escher_track


def pairs():
    def view(wing,eye,chest,xy):
        rgb = read_png(FIELD.parent/'reference'/f'{wing}{eye}{chest}.png')
        return np.frombuffer(shift(rgb,xy),dtype=np.uint8).astype(np.uint16)
    labels,frames = [],[]
    for k in range(3):
        for x,y in [(-5,2),(-3,-4),(0,0),(2,-3),(4,1),(5,4)]:
            for a,b in [([x,y],[-x,-y]),([-x,-y],[x,y])]:
                for wings,eyes in [(1,1),(0,1),(1,0),(0,0)]:
                    for w,e in [(0,0),(wings,eyes)]:
                        mixed = (view(w,0,k,a)+view(0,e,(k+1)%3,b))//2
                        frames.append(mixed.astype(np.uint8).tobytes())
                    labels.append([a if wings else None,b if eyes else None])
    return frames,labels


def exposures():
    frames,labels = pairs()
    jitter = frames.copy()
    moved = []
    for i,target in enumerate(labels):
        dx,dy = [(1,0),(0,-1),(-1,0),(0,1)][(i//4)%4]
        jitter[2*i+1] = shift(list(frames[2*i+1]),[dx,dy],True)
        moved.append([None if p is None else [p[0]+dx,p[1]+dy] for p in target])
    return frames,labels,jitter,moved


def run(folder):
    frames,labels,jitter,moved = exposures()
    report = []
    for seed in (11,29,47):
        gene = escher_track.write(seed)
        for mode,exposures,truth in [('still',frames,labels),('moving',jitter,moved),
                                     ('registered',jitter,moved)]:
            outcomes = observe(gene,exposures,paired=True,register=mode=='registered')['result'][1::2]
            scores = [sum(all(result) and [p['seen'] for p in result]==target
                          for result,target in zip(outcomes[j::4],truth[j::4])) for j in range(4)]
            print(seed,mode,scores,flush=True)
            report.append(dict(seed=seed,mode=mode,scores=scores,results=outcomes))
    (folder/'pairs.json').write_text(json.dumps(dict(expected=labels,moved=moved,report=report),
                                                separators=(',',':')),'utf8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=FIELD.parent/'motion')
    run(parser.parse_args().folder)
