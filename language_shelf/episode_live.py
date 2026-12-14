"""Run the matched interruption, then change which pursuit the beetle stops."""
import json
from pathlib import Path
import numpy as np
import torch
from bug import bug
from .episode_check import archive, refer, Hive, BASE, MOTH


@torch.no_grad()
def trial(program, fresh, phrase, side):
    torch.manual_seed(11)
    brain = bug.make(2, 4)
    body = bug.M.Millipede(4)
    body.reset(11)
    body.th = 0.

    def head():
        return body.to_world(body.shape()[0][0] + np.array([bug.M.SEG / 2, 0]))

    goals = head() + np.array([[0,0],[5,3*side],[5,-3*side]])
    hive = Hive(program=program)
    events = {0:("new",0,BASE), 50:("stop",0), 60:("new",1,MOTH)}
    trace = []
    for t in range(181):
        if t==100:
            assert hive.out["matches"]==1
            events[t] = ("new",2,BASE) if fresh else ("resume",hive.out["answer"])
        if t==120:
            lane = refer(hive.out, phrase, (0,2 if fresh else 1), 0)
            events[t] = ("stop",lane)
        r = hive.tick(*events.get(t,()), hunger="100" if 40<=t<60 else "000")
        targets = [r[f"b{i}_target"] for i in range(3)
                   if r[f"b{i}_active"] and r[f"b{i}_actor"]==0]
        pose = head()
        eyes = bug.SK.eyes(pose, body.th, goals[targets])
        trace.append(dict(t=t, head=pose.tolist(), eyes=eyes.tolist(), targets=targets,
                          focus=r["focus"], past=r["b0_ever"], open0=r["b0_open"]))
        if t<180:
            act,_ = brain.step(eyes, body.a, body.h, body.side, body.sg)
            body.step(act)
    return trace


if __name__ == "__main__":
    torch.set_num_threads(1)
    program = archive()
    report = {}
    for side in (-1,1):
        runs = dict(resumed=trial(program,False,"the earlier one",side),
                    fresh=trial(program,True,"the earlier one",side),
                    resumed_it=trial(program,False,"The beetle no longer follows it.",side),
                    fresh_it=trial(program,True,"The beetle no longer follows it.",side))
        a,b,c,d = runs.values()
        assert a==c and b[:120]==d[:120]
        assert all(x["head"]==y["head"] and x["eyes"]==y["eyes"] for x,y in zip(a[:120],b))
        assert a[120]["head"]==b[120]["head"] and a[120]["eyes"]!=b[120]["eyes"]
        assert a[-1]["head"]!=b[-1]["head"] and a[-1]["head"]==d[-1]["head"]
        print(side, a[120], b[120], np.linalg.norm(np.subtract(a[-1]["head"],b[-1]["head"])))
        report[side] = {k:[v[t] for t in (0,40,50,60,100,119,120,121,180)] for k,v in runs.items()}
    Path(__file__).with_name("episode_live.json").write_text(json.dumps(report,indent=2)+"\n")
