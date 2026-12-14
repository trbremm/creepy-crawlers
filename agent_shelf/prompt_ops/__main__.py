"""Run a bounded Reviewer on an editable binary scene."""
import argparse
import json
from pathlib import Path
from .machine import program, run, REVIEW
from .surfaces import NAMES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bits", help="claim, observed, irrelevant, e.g. 010")
    parser.add_argument("--names", choices=["abc","colors","review"], default="review")
    parser.add_argument("--order", default="012")
    parser.add_argument("--genome", type=Path, help="override default programs with a JSON node list")
    args = parser.parse_args()
    if sorted(args.order)!=list("012") or len(args.bits)!=3 or set(args.bits)-set("01"):
        parser.error("use three bits and a permutation of 012")
    names = NAMES[["abc","colors","review"].index(args.names)].split()
    scene = tuple((names[i],int(args.bits[i])) for i in map(int,args.order))
    exact = program()
    exact[2][-1] = exact[3][-1] = "exact"
    variants = {"isolated":program(), "placed":REVIEW, "shared":program(shared=True),
                "reversed":program(shared=True,reverse=True), "reference":exact}
    if args.genome:
        variants = {args.genome.name:json.loads(args.genome.read_text())}
    print(dict(scene))
    for label,graph in variants.items():
        out = run(graph,scene,names)
        print(label, out["answer"], {k:v for k,v in out["state"].items() if type(v) is int})
        for p in out["prompts"]:
            print("  ",p.strip().replace("\n","  "))
    print("Source check:", "close" if args.bits[0]==args.bits[1] else "challenge")


if __name__ == "__main__":
    main()
