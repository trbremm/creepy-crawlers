"""Change cue reliability at a single inspection booth while learning continues."""
import numpy as np
import torch
from volumes.glands import Glands
from volumes.reinforcers import ARMS, Inspect
from .endurance_play import learn
from .reinforcers import attempt, recover


@torch.no_grad()
def play(arm, reader_type=Inspect):
    torch.set_num_threads(1)
    print("Learning the charge dock. Then type useful, sham or steady and a multiple of 4.")
    (body,old,c),texture = learn(True)
    g = Glands(body.board,2003)
    g.tissue,g.interest,g.rng = old.tissue,old.interest,old.rng
    reader = reader_type(g,arm)
    rng = np.random.default_rng(1408)
    while True:
        try:
            words = input("Try useful 24 or sham 24. q exits > ").lower().split()
            if words==["q"]:
                return
            kind,count = words
            n = int(count)
            if kind not in ("useful","sham","steady") or not 4<=n<=144 or n%4:
                raise ValueError()
        except EOFError:
            return
        except ValueError:
            print("Use 4 to 144 visits in multiples of four.")
            continue
        paid,correct,cost = 0,0,0.
        responses = []
        for _ in range(n//4):
            for k in rng.permutation(4):
                full = kind=="steady" or bool(k%2)
                signal = int(k//2) if kind=="sham" else int(not full)
                case = (0,full,signal,kind)
                loss = texture.approach([True])[0]
                e = attempt((body,g,c),reader,case,loss)
                after = float(texture.finish([int(not e["delivered"])])[0])
                start,before,mid,end = (np.array(e[k]) for k in ("start","before","immediate","final"))
                rested = recover(before,mid,end,loss-after,False,False)
                g.settle(before,mid,end,after,rested)
                trace = reader.learn(start,end,rested)
                if isinstance(trace,dict) and "response" in trace:
                    responses.append(float(np.sqrt(np.mean(np.square(trace["response"])))))
                paid += e["inspect"]
                correct += int(bool(e["delivered"])==full)
                cost += float(rested@rested)
        print(f"Inspected {paid}/{n}, correct dock actions {correct}/{n}, mean cost {cost/n:.4f}")
        if responses:
            print(f"Next mean gain {reader.gain.mean():.3f}, mean sensitivity this block {np.mean(responses):.3f}")


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=ARMS,default="coupled")
    play(parser.parse_args().arm)
