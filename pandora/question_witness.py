"""Interpolate the invisible part of one measured random cut."""
import argparse
import json
import numpy as np
from mendel import question_pruning
from .question_pruning import DIR, disconnect, restore, QuestionSleeper, quiet, TOUCH


def run(scale):
    disconnect()
    record = json.loads((DIR/"results.json").read_bytes())
    board = question_pruning.grow(record["genome"])
    file = DIR/"checkpoints/1321_0_288.npz"
    reader,c = restore(board,file,QuestionSleeper)
    state = reader.gate.rng.bit_generator.state
    initial = reader.memory[0].copy()
    cut = quiet(restore(board,file,QuestionSleeper)[0],"random_full",False)
    delta = -initial.copy()
    delta[cut.rows] += cut.memory[0]
    q = initial.T/np.linalg.norm(initial,axis=0)[:,None]
    # Independent least-squares check of the projection used by the audit.
    visible = q.T @ np.linalg.lstsq(q.T,delta,rcond=1e-12)[0]
    hidden = delta-visible
    assert np.max(np.abs(q @ hidden)) < 1e-10
    arms = next(r["arms"] for r in record["records"] if r["seed"]==1321 and not r["swap"])
    for angle in range(15,360,30):
        a = np.deg2rad(angle)
        reader.sense((.06*np.cos(a),.06*np.sin(a)))
        for j in (0,1):
            values = []
            for d in (0.,delta,hidden,scale*hidden):
                reader.memory[0] = initial+d
                reader.gate.rng.bit_generator.state = state
                values.append([reader.ask(TOUCH[j],np.array([.9,.2]))[1] for _ in range(32)])
            for k,(before,after,alone,test) in enumerate(zip(*values)):
                if (before>0)!=(after>0) and (after>0)==(alone>0):
                    for key,v in (("before",before),("random_full",after)):
                        assert bool(arms[key]["ring"][angle//30][k] & (2-j))==(v>0)
                    print("Angle, booth, fluctuation (zero-based)",angle,j,k)
                    print("Before, random, invisible only, scaled",before,after,alone,test)
                    print("Max internal answer change at scale",scale,np.max(np.abs(q @ (scale*hidden))))
                    return
    raise AssertionError("No matching flip")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scale",type=float,default=.5)
    run(p.parse_args().scale)
