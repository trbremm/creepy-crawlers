"""Relearn a single history and try counterfactual loads without further training."""
import json
import torch
import numpy as np
from mendel.oriented import grow
from volumes.grain import Grain
from volumes.endurance import Endure, Texture
from .endurance import ROOT, crossing, batch


def learn(variety):
    board = grow(json.loads((ROOT/"frankenbolt-grain/strip/genome.json").read_bytes()))
    b, g = Grain(board,903), Endure(board,2003)
    for _ in range(10):
        crossing(b,9,9,-1,0,"live")
    row = b,g,dict(seed=903,side=-1,target=0,useful=0,variety=variety)
    texture = Texture([903])
    rng = np.random.default_rng(1203)
    for _ in range(8):
        for k in rng.permutation(12):
            needs = (.88,.4) if k<6 else (.4,.88)
            batch([row],texture,[(int(k%3),needs)],[bool((k//3)%2)],["long"],True)
    return row,texture


@torch.no_grad()
def play():
    torch.set_num_threads(1)
    print("Learning both environments. A pays charge, B gives only strain, I is idle.")
    worlds = {key:learn(key=="change") for key in ("change","same")}
    print("Enter cue, charge deficit, heat deficit, texture, world. Example: A .90 .20 repeat change")
    print("Texture: repeat or fresh. World: change or same. q exits.")
    while True:
        try:
            cmd = input("> ").strip().lower()
        except EOFError:
            return
        if cmd=="q":
            return
        try:
            cue,x,y,s,w = cmd.split()
            needs = float(x),float(y)
            if not (cue in ("a","b","i") and s in ("fresh","repeat") and w in worlds
                    and all(.2<=n<=.9 for n in needs)):
                raise ValueError()
        except ValueError:
            print("Try A .55 .45 fresh same. Deficits run from .20 to .90.")
            continue
        row,texture = worlds[w]
        b,g,_ = row
        bs,gs = b.rng.bit_generator.state,g.rng.bit_generator.state
        print("Read             Choice    Charge   Heat   Touch response loss")
        for arm,label in (("near","Immediate"),("half","Half late"),("long","Full"),
                          ("boredom","Full, no boredom")):
            e = batch([row],texture,[(("a","b","i").index(cue),needs)],[s=="repeat"],[arm])[0]
            print(f"{label:16} {'endure' if e['delivered'] else 'stop':9} "
                  f"{e['final'][0]:.3f}   {e['final'][1]:.3f}   {e['bored']:.3f} -> {e['after']:.3f}")
            b.rng.bit_generator.state = bs
            g.rng.bit_generator.state = gs


if __name__=="__main__":
    play()
