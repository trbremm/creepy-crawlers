"""Sensor gating on the existing four-segment bug. No motor override."""
import json
import numpy as np
import torch
from bug import bug
from .clause import BASE, PAUSE, STOP, Scene
from .school import load


@torch.no_grad()
def trial(sentence):
    torch.manual_seed(11)
    brain = bug.make(2, 4)
    body = bug.M.Millipede(4)
    body.reset(11)
    body.th = 0.
    def head():
        return body.to_world(body.shape()[0][0] + np.array([bug.M.SEG / 2, 0]))
    goals = head() + np.array([[0, 0], [5, 3], [5, -3]])
    scene = Scene(detector=load())
    trace = []
    for t in range(241):
        pose = head()
        r = scene.tick({0: BASE, 40: sentence}.get(t, ""), "100" if 40<=t<100 else "000")
        see = r["actor"] == 0 and r["active"]
        food = goals[[r["target"]]] if see else goals[:0]
        eyes = bug.SK.eyes(pose, body.th, food)
        if t in (0, 40, 99, 100, 160, 240):
            trace.append(dict(t=t, head=pose.tolist(), eyes=eyes.tolist(), pursuit=int(see),
                              distance=np.linalg.norm(goals[1:]-pose, axis=1).tolist()))
        if t<240:
            act, _ = brain.step(eyes, body.a, body.h, body.side, body.sg)
            body.step(act)
    return trace


if __name__ == "__main__":
    rows = {text: trial(text) for text in [BASE, "The light is followed by the beetle.",
            PAUSE, STOP, "The beetle follows the moth.", "The light follows the beetle."]}
    print(json.dumps(rows, indent=2))
    a, b, c, d, e, f = rows.values()
    assert a == b and c[:3] == d[:3] and c[3]["head"] == d[3]["head"]
    assert c[3]["eyes"] != d[3]["eyes"] and c[-1]["head"] != d[-1]["head"]
    assert e[-1]["head"] != a[-1]["head"] and f == d
