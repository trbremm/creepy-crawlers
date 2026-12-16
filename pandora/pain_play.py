"""Interact with one straight-strip learner. No saved answers or live model."""
import json
import numpy as np
from mendel.oriented import grow
from volumes.grain import Grain
from volumes.pain import Alarm
from .pain import ROOT, crossing, probe, trial


def play():
    board = grow(json.loads((ROOT/"frankenbolt-pain/release/genome.json").read_bytes()))
    body = Grain(board,903)
    for _ in range(10):
        crossing(body,9,9,-1,0,"live")
    alarm = Alarm(board,1603,"RG")
    shuffle = np.random.default_rng(1203)
    danger = 0
    count = 0
    print("A and B touch the same two pads in opposite orders. A can hurt first.")
    print("a/b: one crossing   train: 32 visits   swap: reverse risk   test: frozen probes   q: exit")
    while True:
        try:
            cmd = input("> ").strip().lower()
        except EOFError:
            break
        if cmd == "q":
            break
        if cmd == "swap":
            danger = 1-danger
            print("Loaded contact:", "AB"[danger])
        elif cmd == "test":
            for case in probe(body,alarm,-1,0,danger,"strain"):
                e = case["live"]
                print("AB"[e["order"]], "at tick",e["release"],
                      "interrupt" if e["reopen"] else "continue", "strain ticks",e["hurt"])
        elif cmd in ("a","b","train"):
            orders = ([int(x) for _ in range(16) for x in shuffle.permutation(2)]
                      if cmd=="train" else [int(cmd=="b")])
            for order in orders:
                e = trial(body,alarm,-1,0,order,danger,5,1.,teach=True,world="strain")
                count += 1
                print(count, "AB"[order], "interrupt" if e["reopen"] else "continue",
                      "strain ticks",e["hurt"],"deficit",round(e["final"][0],3))


if __name__=="__main__":
    play()
