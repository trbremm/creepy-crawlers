"""Replay a hidden intervention. Run python -m descartes.play --help."""
import argparse
import numpy as np
from .tracking import worlds
from .sustained import load
from .gate import Policy, gate
from .questions import plans, trial, SYMBOLS


def replay(row, mode, tick, seed, policy, lag):
    inputs = [x[row:row+1] for x in worlds()]
    inputs[-2][:] = tick
    m = load("beliefs")[seed]
    controller = Policy(gate(load("sustained")[seed]["level"]))
    echo = mode == "echo"
    calls, a, views = trial(m,inputs,"keep" if echo else mode,policy,
                            plans(m),lag=lag if echo else None,controller=controller)
    def draw(label, values):
        text = "".join(values)
        print(f"{label:8} {text[:tick]}|{text[tick:]}")
    print(f"Trial {row}, seed {seed}, {policy}. Bar before tick {tick}.")
    draw("command", (SYMBOLS[i] for i in a[0]))
    if controller.used:
        draw("probe", ("!" if u[0] else " " for u in controller.used))
    for label,v in zip(("left","right"),views):
        draw(label, map(str,v[0]))
    draw("report", (".LR?"[i] for i in calls[0]))
    print("! private random command    . neither    ? both    L/R unique side")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["switch","cut","keep","echo"])
    parser.add_argument("--row", type=int, default=0)
    parser.add_argument("--tick", type=int, default=57)
    parser.add_argument("--seed", choices=["11","29","47"],default="11")
    parser.add_argument("--policy", choices=["learned","active","random","interrupt"],default="learned",
                        help="active always uses two-step planning")
    parser.add_argument("--lag",type=int,default=2)
    args = parser.parse_args()
    if not (0 <= args.row < 256 and 0 <= args.lag <= args.tick < 104):
        parser.error("Use row 0..255 and 0 <= lag <= tick <= 103")
    replay(**vars(args))
