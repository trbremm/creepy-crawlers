"""Evaluate the location sheet, moving readout and one-tick prediction separately."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import json
from .escher_track import shift,observe,escher_track
from .escher_field import png
from .escher_field_school import panel

BLANK = bytes([255])*19200
DIRECTIONS = [v for v in product((-1,0,1),repeat=2) if v!=(0,0)]


def training(rows,reverse=False):
    frames = []
    for i,(dx,dy) in enumerate(DIRECTIONS):
        image = rows[i]['rgb']
        for k in (-1,0,-1 if reverse else 1):
            frames.append(shift(image,[k*dx,k*dy]))
        frames.append(BLANK)
    return frames


def challenge(rows):
    frames,labels = [],[]
    for i,row in enumerate(rows):
        dx,dy = DIRECTIONS[i%8]
        for turn in (False,True):
            for t in range(-3,4):
                k = -t if turn and t>0 else t
                xy = [k*dx+(i%3)-1,k*dy+(i//3)-1]
                hidden = t==1
                frames.append(BLANK if hidden else shift(row['rgb'],xy))
                labels.append(dict(xy=xy,ports=row['ports'],turn=turn,hidden=hidden))
            frames.append(BLANK)
            labels.append(None)
    return frames,labels


def measure(results,labels):
    scores = dict(visible=0,position=0,attributes=0,joint=0,blank_claims=0,
                  straight=0,reversal=0,hold=0)
    for i,(r,l) in enumerate(zip(results,labels,strict=True)):
        if l is None:
            continue
        if l['hidden']:
            scores['blank_claims']+=int(r['seen'] is not None or r['ports'] is not None)
            scores['reversal' if l['turn'] else 'straight']+=int(r['forecast']==l['xy'])
            scores['hold']+=int(results[i-1]['seen']==l['xy'])
        else:
            pos = r['seen']==l['xy']
            attr = r['ports']==l['ports']
            scores['visible']+=1
            scores['position']+=int(pos)
            scores['attributes']+=int(attr)
            scores['joint']+=int(pos and attr)
    return scores


def teach(seed,out):
    gene = escher_track.write(seed)
    train,exam = panel()
    taught = observe(gene,training(train),learn=True)['state']
    opposite = observe(gene,training(train,True),learn=True)['state']
    checkpoint = out/f'{seed}.json'
    checkpoint.write_text(json.dumps(dict(gene=gene,saved=taught),separators=(',',':')),'utf8')
    restored = json.loads(checkpoint.read_bytes())['saved']
    roll = [shift(row['rgb'],[2,0],True) for row in exam]
    roll += [shift(row['rgb'],[0,0]) for row in exam]
    roll += [shift(exam[i]['rgb'],[3,-2]) for i in (1,3,1)]
    report = {}
    for mode in ('live','fixed','position','picture','form'):
        result = observe(gene,roll,restored,**{mode:True})['result']
        report[mode] = dict(roll=sum(r['ports']==row['ports'] for r,row in zip(result,exam)),
            original=sum(r['ports']==row['ports'] for r,row in zip(result[12:],exam)),outputs=result)
    frames,labels = challenge(exam)
    if seed==11:
        (out/'labels.json').write_text(json.dumps(labels,indent=2),'utf8')
    for mode,state in [('straight',restored),('reversed',opposite),('cold',None)]:
        result = observe(gene,frames,state)['result']
        report[mode] = dict(score=measure(result,labels),outputs=result)
        print(seed,mode,report[mode]['score'],flush=True)
        if mode=='straight':
            mid = observe(gene,frames[:4],state)['state']
            assert mid['future']==result[4]['forecast']
            assert observe(gene,frames[4:8],mid)['result']==result[4:8]
            if seed==11:
                for i,frame in enumerate(frames[:7]):
                    (out/f'frame-{i}.png').write_bytes(png(frame))
    (out/f'report-{seed}.json').write_text(json.dumps(report,indent=2),'utf8')


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda s:teach(s,out),(11,29,47)))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
