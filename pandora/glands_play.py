"""Play further visits on a live strip, changing recovery between visits."""
import numpy as np
import torch
from .glands import recover
from .endurance import batch
from .endurance_play import learn
from volumes.glands import Glands


@torch.no_grad()
def play():
    torch.set_num_threads(1)
    print("Learning the charge dock. A delivers, B hurts, I is idle.")
    (body,old,c),texture = learn(True)
    g = Glands(body.board,2003)
    g.tissue,g.interest,g.rng = old.tissue,old.interest,old.rng
    print("Enter cue, charge deficit, heat deficit, strain and novelty. Add a visit count to repeat.")
    print("Try A .55 .45 passing cosmetic 12 or A .55 .45 lasting refresh 12. q exits.")
    while True:
        try:
            words = input("> ").lower().split()
            if words==["q"]:
                return
            cue,x,y,s,n = words[:5]
            count = int(words[5]) if len(words)==6 else 1
            needs = float(x),float(y)
            if not (len(words)<=6 and 1<=count<=100 and cue in ("a","b","i")
                    and all(.2<=v<=.9 for v in needs) and s in ("passing","lasting")
                    and n in ("refresh","cosmetic")):
                raise ValueError()
        except EOFError:
            return
        except ValueError:
            print("Try I .55 .45 passing cosmetic 8. Use deficits .20 to .90 and 1 to 100 visits.")
            continue
        for _ in range(count):
            e = batch([(body,g,c)],texture,[(("a","b","i").index(cue),needs)],[True],["long"])[0]
            before,mid,end = (np.array(e[k]) for k in ("before","immediate","final"))
            rested = recover(before,mid,end,e["bored"]-e["after"],s=="lasting",n=="refresh")
            g.settle(before,mid,end,e["after"],rested)
            print("Go  " if e["delivered"] else "Stop", "after rest",rested.round(3),
                  "next strain and boredom gains",g.sensitivity(None).mean(axis=1).round(3))


if __name__=="__main__":
    play()
