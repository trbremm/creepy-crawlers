"""Decompose the later choice into earlier observed pressures, holding them fixed."""
import sys
import numpy as np
from volumes.horizon_surprise import Explorer
from .horizon_imagine import dna
from .horizon_transfer import read,save,OUT


def profile(row):
    seen = {(i,j):v for i,j,v in row["seen"][:4]}
    return np.array([seen[row["material"],0],seen[0,0]])


def explain(task,board):
    rows = read(OUT/("surprise-stream-"+task+".json"))["rows"]
    parts = []
    changes = []
    for t,r in enumerate(rows):
        before = np.array(r["predictions"]["frozen"])
        now = np.array(r["predictions"]["live"])
        i = r["material"]
        base = profile(r)
        if parts:
            impacts = np.array([[p.imagine(i,base,j)[face] for j,face in r["options"]] for p in parts])
            np.testing.assert_allclose(before+impacts.sum(axis=0),now,rtol=0,atol=1e-10)
            a,b = r["picks"]["frozen"],r["picks"]["live"]
            if a!=b:
                def margin(x):
                    return float((x[b]-x[a]).mean())
                changes.append(dict(t=t,old=r["options"][a],new=r["options"][b],
                                    before=margin(before),after=margin(now),
                                    contributions=[margin(x) for x in impacts],
                                    pivotal=[n for n,x in enumerate(impacts)
                                             if int((now-x).mean(axis=1).argmin())!=b]))
        j,side = r["options"][r["picks"]["live"]]
        part = Explorer(board,6 if task=="motion" else 3)
        part.correct(i,base,j,side,np.array(r["surprise"]))
        parts.append(part)
    return changes


if __name__=="__main__":
    board = dna.grow(read(OUT/"imagine-frozen.json")["recipe"])
    for task in sys.argv[1:]:
        if task=="--verify":
            continue
        records = explain(task,board)
        save("surprise-credit-"+task,records,"--verify" in sys.argv)
        for r in records:
            if r["t"]>=12:
                print(task,r["t"],r["old"],r["new"],r["before"],r["after"],r["pivotal"])
