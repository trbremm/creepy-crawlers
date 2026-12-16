"""Audit saved selections from the felt outcomes, without running the selector."""
import json
import numpy as np
from .dispute_train import ROOT, recipe, disagreement
from .disagreement import disconnect


def audit():
    disconnect()
    board = disagreement.grow(recipe())
    xy = np.asarray(board["volume"]["geometry"]["xyz"])[:,:2]
    axes = xy / np.maximum(np.linalg.norm(xy,axis=1,keepdims=True),1e-12)
    total = 0
    exact = json.loads((ROOT/"exact.json").read_bytes())
    for name in ("fresh","repeat"):
        report = json.loads((ROOT/(name+".json")).read_bytes())
        assert report["genome"]==recipe()
        for case,control in zip(report["records"],exact[name],strict=True):
            seed,swap = case["seed"],case["swap"]
            assert (seed,swap)==(control["seed"],control["swap"])
            with np.load(ROOT/"checkpoints"/f"{seed}_{swap}_288.npz",allow_pickle=False) as cp:
                rows = cp["episodes"][:285]
                memory = cp["memory"][0]
            seam = board["seam"]
            rng = np.random.default_rng(seam["founder"])
            w = rng.normal(size=(len(memory),14))*seam.get("frequency",1)
            phase = rng.uniform(-np.pi,np.pi,len(memory))
            trace,arms = case["trace"],case["arms"]
            assert sum(trace["visits"])==285
            for i,a in enumerate(trace["address"]):
                chosen = rows[np.all(rows[:,:5]==a,axis=1)]
                assert len(chosen)==trace["visits"][i]
                key = np.cos(w @ np.r_[np.arcsinh(np.array(a[:4])/seam["width"]),np.zeros(8),4*a[4]-2,0]+phase)
                err = chosen[:,5:] @ axes.T - (key/np.linalg.norm(key)) @ memory
                # Triangle inequality gap equals twice the smaller signed mass.
                score = np.mean(np.abs(err))-np.mean(np.abs(err.mean(axis=0)))
                assert abs(score-trace["conflict"][i])<1e-12
            weights = np.array(trace["conflict"])*trace["eligible"]
            quota = 48*weights/weights.sum()
            assert np.max(np.abs(quota-arms["conflict"]["counts"]))<1
            fantasies = set(map(tuple,arms["conflict"]["imagined"]))
            assert len(fantasies)==48 and not fantasies.intersection(map(tuple,trace["address"]))
            base = arms["before"]
            for arm,record in arms.items():
                assert len(set(record["removed"]))==(0 if arm=="before" else 256)
                assert np.sum(np.array(record["ring"])!=base["ring"])==record["changed"]
                assert sum(record["success"])==record["both"]
                if arm in control["arms"]:
                    raw = control["arms"][arm]
                    assert np.isclose(np.sqrt(np.average(raw["error"],weights=trace["conflict"])),raw["drift"])
            total += 1
    print(total,"histories verified")


if __name__=="__main__":
    audit()
