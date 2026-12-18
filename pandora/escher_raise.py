"""Continue an offline bird pupil in a fresh directory, following Oppenheimer #302."""
import argparse
import json
from pathlib import Path
from .escher_field_school import dna, panel, smooth, session, png


def grow(out, seed, lessons, resume=None):
    gene = dna.developmental(seed)
    saved = None
    if resume:
        prior = json.loads((resume/f'{seed}.json').read_bytes())
        if prior['gene']!=gene:
            raise ValueError('Expected the same developmental genome')
        saved = prior['saved']
    train,_ = panel()
    samples = {'clear':train,'blur':smooth(train)}
    out.mkdir(parents=True,exist_ok=False)
    history = []
    for lesson in lessons:
        step = session(gene,'life',[samples[lesson]],saved)
        saved = step['saved']
        event, = step['events']
        rgb, = session(gene,'draw',[[0,1,0]],saved)
        (out/f"{event['age']}.png").write_bytes(png(rgb))
        history.append(dict(lesson=lesson,**event))
        print(lesson,event['age'],event['after']['sites'],flush=True)
    (out/f'{seed}.json').write_text(json.dumps(dict(gene=gene,saved=saved),
                                              separators=(',',':')),'utf8')
    (out/'history.json').write_text(json.dumps(history)+'\n','utf8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--resume',type=Path)
    parser.add_argument('--seed',type=int,choices=[11,29,47],default=11)
    parser.add_argument('lessons',nargs='+',choices=['clear','blur'])
    args=parser.parse_args()
    grow(args.out,args.seed,args.lessons,args.resume)
