"""Diagnostic continuation, no new selection. python -m volumes.turn_tune_check"""
import json
import sys
import numpy as np
from .genome_turn_tune import PATH, WARM, metrics, run

DEST = PATH.with_name('turn_tune_check.json')


def report(rows):
    tail = rows[WARM:]
    angle = abs(np.angle(np.exp(1j*tail[...,9])))
    rate = abs(tail[...,10])
    aligned = (angle < np.pi/12) & (rate < .08)
    counts = np.cumsum(aligned, axis=0)
    holds = counts[31:].copy()
    holds[1:] -= counts[:-32]
    caught = holds == 32
    first = np.where(caught.any(0), caught.argmax(0)+32, -1)
    summary = metrics(rows)
    for i,stats in enumerate(summary):
        stats.update(fraction=float(aligned[:,i].mean()), first=first[i].tolist(),
                     final_each=aligned[-32:,i].all(0).tolist(),
                     first_case=[[t+1,float(np.degrees(angle[t,i,0])),
                                  float(rate[t,i,0])] for t in (0,63,191,255,319,383,511,767)])
    return summary


def main():
    saved = json.loads(PATH.read_text())
    genes = np.array([l['winner'] for l in saved['lines']])
    world = tuple(map(np.array,saved['trials']))
    a,b,w,v,p = world
    def trial(inputs=world, mode='live', **kw):
        return run(genes,inputs,mode,True,end=WARM+768,**kw)
    live = trial()
    assert metrics(live[:WARM+192]) == saved['results']['live']
    still = trial(mode='still')
    steady = trial((a,a,w,w,p))
    delayed = trial(samples=still)
    assert np.array_equal(delayed[:WARM+1],live[:WARM+1])
    assert np.array_equal(delayed[...,4:6],still[...,4:6])
    assert np.array_equal(delayed[...,1],still[...,1])
    out = dict(live=report(live),still=report(still),stationary_samples=report(delayed),
               turn_only=report(trial((a,b,w,w,p))),rate_only=report(trial((a,a,w,v,p))),
               kick=report(trial(mode='kick')),kick_replay=report(trial(mode='kick',samples=steady)),
               gain=report(trial(mode='gain')))
    for mode in ('live','deaf','still'):
        out['no_cross_'+mode] = report(trial(mode=mode,uncouple=True))
    for k,records in out.items():
        print(k,[(r['aim'],r['tune'],r['both'],r['first'][0],
                  round(r['fraction'],3),round(r['coherent'],3)) for r in records])
    if '--replay' in sys.argv:
        assert json.loads(DEST.read_text()) == out
    else:
        DEST.write_text(json.dumps(out,allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
