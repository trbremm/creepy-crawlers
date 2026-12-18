"""An independent bird panel for the reciprocal picture school."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import json
from mendel import shared_picture as dna
from .escher_field import ROOT, name, png, read_png, session


def panel():
    folder = ROOT/'escher/bird/field/reference'
    train,exam = [],[]
    for i,j,k in product(range(4),range(3),range(3)):
        ports = [i,j,k]
        dest = exam if k==(i+j+2)%3 else train
        dest.append(dict(ports=ports,rgb=read_png(folder/name(ports))))
    return train,exam


def smooth(rows):
    out = []
    for r in rows:
        rgb = r['rgb'].copy()
        for y in range(0,80,2):
            for x in range(0,80,2):
                for c in range(3):
                    a = 3*(y*80+x)+c
                    ids = [a,a+3,a+240,a+243]
                    mean = (sum(rgb[i] for i in ids)+2)//4
                    for i in ids:
                        rgb[i] = mean
        out.append(dict(ports=r['ports'],rgb=rgb))
    return out


def assess(gene,saved,exam,mode='live',split=False,exchange=False):
    ports = [r['ports'] for r in exam]
    teacher = [r['rgb'] for r in exam]
    args = (saved,mode,split,exchange)
    pics = session(gene,'draw',ports,*args)
    # Descriptions see only exposures, never the source ports or filenames.
    read = session(gene,'describe',teacher+pics,*args)
    predictions = [r['ports'] for r in read]
    n = len(ports)
    errors = [sum(abs(a-b) for a,b in zip(x,y,strict=True))/len(x)
              for x,y in zip(pics,teacher,strict=True)]
    return dict(teacher=sum(a==b for a,b in zip(ports,predictions[:n])),
                own=sum(a==b for a,b in zip(ports,predictions[n:])),
                mean=sum(errors)/n,errors=errors,independent=predictions[:n],
                self_read=predictions[n:]),pics


def run_seed(seed,out):
    train,exam = panel()
    coarse = smooth(train)
    phases = [train,coarse,coarse,train]
    report = dict(ports=[r['ports'] for r in exam])
    for arm in ['adaptive','small','full','retain','direct','wrong']:
        if arm in ('direct','wrong'):
            gene = dna.write(seed)
            mode = 'direct' if arm=='direct' else 'live'
            items = train if arm=='direct' else [dict(r,ports=[(r['ports'][0]+1)%4,*r['ports'][1:]]) for r in train]
            saved = session(gene,'school',items,mode=mode)
            score,_ = assess(gene,saved,exam,mode)
            report[arm]=dict(score=score)
        else:
            gene = dna.developmental(seed,arm)
            life = session(gene,'life',phases)
            saved = life['saved']
            events = [{k:v for k,v in e.items() if k!='leaves'} for e in life['events']]
            score,pics = assess(gene,saved,exam)
            report[arm] = dict(events=events,score=score)
            if arm=='adaptive':
                cold = None
                for i,interval in enumerate(phases):
                    part = session(gene,'life',[interval],cold)
                    assert part['events'][0]==life['events'][i]
                    cold = part['saved']
                    if i==2:
                        report['coarse'] = assess(gene,cold,exam)[0]
                assert saved==cold
                report['cut'] = assess(gene,cold,exam,split=True)[0]
                report['exchange'] = assess(gene,cold,exam,exchange=True)[0]
                (out/f'{seed}.json').write_text(json.dumps(dict(gene=gene,saved=saved),
                                             separators=(',',':')),'utf8')
                if seed==11:
                    for p,r in zip(pics,exam):
                        (out/name(r['ports'])).write_bytes(png(p))
                    replay = session(gene,'describe',[read_png(out/name(r['ports'])) for r in exam],cold)
                    assert [x['ports'] for x in replay]==score['self_read']
        print(seed,arm,score['teacher'],score['own'],round(score['mean'],3),flush=True)
        (out/f'report-{seed}.json').write_text(json.dumps(report,indent=2)+'\n','utf8')


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda s:run_seed(s,out),(11,29,47)))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
