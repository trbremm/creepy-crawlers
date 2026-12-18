"""Direct physical interventions and offline one-tick scoring."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from mendel import reafference
from .chronos import ROOT
from .chronos_score import score


def run(board,seed,**opts):
    files=['pandora/reafference.mjs','volumes/voice.mjs','volumes/reafference.mjs']
    return json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(dict(board=board,seed=seed,**opts),allow_nan=False).encode(),
        cwd=ROOT,timeout=180))


def measure(seed):
    board=reafference.grow(reafference.write())
    def sim(**kwargs):
        return run(board,seed,**kwargs)
    early=sim(train=True,ticks=3000,save=True)
    state=early['end']
    ticks=1152
    quiet=sim(start=state,ticks=ticks,save=True)
    partial=sim(start=state,ticks=513,save=True)
    rest=sim(start=partial['end'],ticks=ticks-513,save=True)
    if (partial['frames']+rest['frames']!=quiet['frames'] or
            rest['end']!=quiet['end'] or
            partial['moves']+[[t+513,k,v] for t,k,v in rest['moves']]!=quiet['moves']):
        raise ValueError('physical restart drift')
    for mode,events in quiet['events'].items():
        if partial['events'][mode]+[[t+513,k] for t,k in rest['events'][mode]]!=events:
            raise ValueError('reader restart drift')
    if not early['moves'] or not quiet['moves']:
        raise ValueError('no spontaneous movement')
    passive=sim(start=state,ticks=ticks,passive=True,hits=quiet['moves'])
    if passive['frames']!=quiet['frames']:
        raise ValueError('yoked motion changed')
    if passive['events']['sensory']!=quiet['events']['sensory']:
        raise ValueError('sensory leak')
    groups={}
    def record(name,row,hits):
        truth=[[t,k] for t,k,_ in hits]
        counts={m:score(truth,events,1,0) for m,events in row['events'].items()}
        groups[name]=dict(moves=row['moves'],hits=hits,events=row['events'],scores=counts)
        print(seed,name,counts['full'])
    record('self',quiet,[])
    record('yoked',passive,quiet['moves'])
    # Same command AND identical displacement. Only the examiner knows
    # a blocked act was replaced by a coincident tap of equal strength.
    alias=sim(start=state,ticks=ticks,blocked=True,hits=quiet['moves'])
    if any(alias[k]!=quiet[k] for k in alias):
        raise ValueError('substitution drift')
    record('substitution',alias,quiet['moves'])
    record('blocked',sim(start=state,ticks=ticks,blocked=True),[])
    disconnected=sim(start=state,ticks=ticks,feedback=False)
    record('feedbackCut',disconnected,[])
    taps=[[t,(t//47)%8,1] for t in range(13,ticks-8,47)]
    record('independent',sim(start=state,ticks=ticks,hits=taps),taps)
    for name,offset,power in [('same',0,1),('weak',0,.7),('opposite',4,1)]:
        row=sim(start=state,ticks=ticks,probe=dict(offset=offset,power=power))
        record(name,row,row['inserted'])
    if not any(any(frame) for frame in quiet['frames']):
        raise ValueError('no physical motion')
    if quiet['moves'][-1][0]>=ticks-1:
        raise ValueError('unscored last movement')
    return dict(seed=seed,trainingMoves=early['moves'],weights=state['ears']['full']['w'],
                trainEvents={m:len(v) for m,v in early['events'].items()},
                peak=max(abs(x) for frame in quiet['frames'] for x in frame),
                changedByTap=groups['independent']['moves']!=quiet['moves'],
                changed=disconnected['moves']!=quiet['moves'],groups=groups)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(measure,[307,311,313] if args.held else [11]))
    if args.out:
        args.out.write_text(json.dumps(rows,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
