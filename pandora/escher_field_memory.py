"""One matched fork based on Oppenheimer's missing-puppy comparison."""
import argparse
import json
from pathlib import Path
import random
from mendel import shared_picture as dna
from .escher_field_school import panel, smooth, assess, session, png


def run(folder):
    train,exam = panel()
    blurred = smooth([r for r in train if r['ports'][0]!=0])
    rows = blurred+blurred[:6]
    gene = dna.developmental(11)
    start = session(gene,'life',[train,rows])['saved']
    eligible = [i for i,x in enumerate(start['leaves']) if x]
    report = {}
    for arm in ['adaptive','unprotected',151,157,163]:
        shuffled = isinstance(arm,int)
        child = dna.developmental(11,'displaced' if shuffled else arm)
        exposure = rows
        if shuffled:
            kept = set(random.Random(arm).sample(eligible,report['adaptive']['kept']))
            mask = [int(i in kept) for i in range(len(start['leaves']))]
            half = len(mask)//2
            exposure = dict(rows=rows,control=mask[half:]+mask[:half])
        step = session(child,'life',[exposure],start)
        saved = step['saved']
        if shuffled:
            assert saved['leaves']==mask
        score,pics = assess(child,saved,exam)
        report[str(arm)]=dict(kept=sum(saved['leaves']),score=score,
                              absent_error=sum(score['errors'][:3])/3)
        (folder/f'rare-{arm}.png').write_bytes(png(pics[1]))
        print(arm,sum(saved['leaves']),score['teacher'],score['errors'][:3],flush=True)
    (folder/'rare.json').write_text(json.dumps(report,indent=2)+'\n','utf8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,required=True)
    run(parser.parse_args().folder)
