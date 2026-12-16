"""Reproduce the explorer's decisions without access to sixth-trial measurements."""
from pathlib import Path
from functools import lru_cache
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from pandora.horizon_imagine_run import plan,read,OUT
from pandora.horizon_imagine import TASKS,load,dna

board = dna.grow(read(OUT/"imagine-frozen.json")["recipe"])
for task,shape in zip(TASKS,[(6,7),(5,4)]):
    panels = read(OUT/("imagine-plan-"+task+".json"))
    visible = {(n,i,j):np.array(v) for n,p in enumerate(panels) for i,j,v in p["prefix"]}
    assert len(visible)==60
    @lru_cache(None)
    def measured(n,i,j):
        return visible[n,i,j]
    assert plan(task,measured,shape)==panels
    net = load(task,board,shape[1]-1)
    assert not net.active.any()
    switches = []
    for n,p in enumerate(panels):
        i = p["material"]
        base = np.array([visible[n,i,0],visible[n,0,0]])
        picks = []
        for o in p["options"]:
            assert (n,i,o["edit"]) not in visible and (n,0,o["edit"]) not in visible
            h,u = net.cue(i,base,o["edit"])
            y = net.recall(h,u)
            np.testing.assert_array_equal(y[::-1],net.recall(h,u,-1))
            np.testing.assert_array_equal(net.recall(h,u,material=net.active),np.zeros((2,2)))
            if i:
                np.testing.assert_array_equal(base+y,o["predictions"]["imagine"])
                picks.append(int((base+y)[1].mean()<(base+y)[0].mean()-1e-12))
        if len(set(picks))>1:
            switches.append(n)
    print(task,"reproduced from 60 visible trials, edit-dependent choices in rows",switches)
