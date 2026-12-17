"""Run python -m mozart --help."""
import argparse
import json
from pathlib import Path
import numpy as np

from . import inspect


def main():
    parser = argparse.ArgumentParser(description="Mozart | inspect rhythms in simulated tissue")
    sub = parser.add_subparsers(dest="action", required=True)
    neighbors = sub.add_parser("neighbors", help="test learned lateral subtraction")
    neighbors.add_argument("--out", type=Path, required=True)
    neighbors.add_argument("--seeds", nargs="+", type=int, default=list(range(261,267)))
    angles = sub.add_parser("angles", help="grow a projection from neighboring chords")
    angles.add_argument("--out", type=Path, required=True)
    angles.add_argument("--seeds", nargs="+", type=int, default=list(range(251,257)))
    feedback = sub.add_parser("feedback", help="test an unlabeled receiver with delayed self-input")
    feedback.add_argument("--out", type=Path, required=True)
    feedback.add_argument("--regulate", action="store_true", help="adapt excitability during growth")
    feedback.add_argument("--replay", action="store_true", help="check saved receiver weights")
    feedback.add_argument("--seeds", nargs="+", type=int, default=list(range(221, 227)))
    access = sub.add_parser("access", help="cue one visual patch after unlabeled experience")
    access.add_argument("--out", type=Path, required=True)
    access.add_argument("--baseline", action="store_true", help="compare with preceding dark activity")
    access.add_argument("--seeds", nargs="+", type=int, default=list(range(191, 197)))
    sight = sub.add_parser("sight", help="develop on unlabeled moving light or replay saved weights")
    sight.add_argument("--out", type=Path, required=True)
    sight.add_argument("--seeds", nargs="+", type=int, default=list(range(181, 187)))
    sight.add_argument("--replay", action="store_true")
    listen = sub.add_parser("listen", help="measure named columns of a CSV, one row per tick")
    listen.add_argument("csv", type=Path)
    listen.add_argument("--columns", nargs="+", help="use only these signal columns")
    listen.add_argument("--start", type=int, default=0)
    listen.add_argument("--stop", type=int)
    chord = sub.add_parser("chord", help="test memory across three independent regions")
    chord.add_argument("--seeds", nargs="+", type=int, default=list(range(151, 157)))
    chord.add_argument("--gain", type=float, default=.25)
    chord.add_argument("--out", type=Path, required=True)
    rings = sub.add_parser("rings", help="open and close a one-way valve between shelf rings")
    rings.add_argument("--gain", type=float, default=.25)
    rings.add_argument("--density", type=float, default=1.)
    rings.add_argument("--seeds", nargs="+", type=int, default=[131, 132, 133])
    rings.add_argument("--lengths", nargs="+", type=int, default=[5, 7, 9])
    rings.add_argument("--out", type=Path, required=True)
    rings.add_argument("--traces", action="store_true", help="also save one CSV per pairing")
    args = parser.parse_args()
    if args.action == "neighbors":
        from pandora.mozart_neighbors import main as neighbors_main
        return neighbors_main(args.out, args.seeds)
    if args.action == "angles":
        from pandora.mozart_angles import main as angles_main
        return angles_main(args.out, args.seeds)
    if args.action == "feedback":
        from pandora.mozart_return import main as feedback_main
        return feedback_main(args.out, args.seeds, args.regulate, args.replay)
    if args.action == "access":
        from pandora.mozart_access import main as recall
        return recall(args.out, args.seeds, args.baseline)
    if args.action == "sight":
        from pandora.mozart_sight import main as sight_main
        return sight_main(["--out", str(args.out), "--seeds", *map(str, args.seeds)]
                          + (["--replay"] if args.replay else []))
    if args.action == "listen":
        data = np.genfromtxt(args.csv, delimiter=",", names=True, ndmin=1)
        columns = args.columns or data.dtype.names
        if not set(columns).issubset(data.dtype.names):
            parser.error(f"choose from {data.dtype.names}")
        print(json.dumps(inspect({k: data[k][args.start:args.stop] for k in columns}), indent=2))
        return
    if args.action == "chord":
        from pandora.mozart_chord import trial, torch
        if not 0 <= args.gain <= 1:
            parser.error("gain must be between zero and one")
        torch.set_num_threads(1)
        args.out.mkdir(parents=True, exist_ok=True)
        rows = []
        print("seed   frozen first   ABC late   best pair late   common A B C late")
        for seed in args.seeds:
            r = trial(seed, args.gain)
            rows.append(r)
            pair = max(r["sweep"][k+"_all"][7] for k in ("AB","AC","BC"))
            print(seed, r["sweep"]["frozen"][4], r["sweep"]["ABC"][7], pair,
                  *(r["common"][k][7] for k in "ABC"), flush=True)
        (args.out/"chord.json").write_text(json.dumps(dict(gain=args.gain, rows=rows),
                                                      indent=2, allow_nan=False)+"\n", encoding="utf8")
        return
    if not (.5 <= args.density <= 3 and 0 <= args.gain <= 1 and
            all(3 <= n <= 31 and n % 2 for n in args.lengths)):
        parser.error("density .5–3, gain 0–1, odd lengths 3–31")
    from pandora.mozart import run, assay, PART, WINDOW, torch
    torch.set_num_threads(1)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    print("seed slices   free A/B periods    open   cut   after   late label   dominant/4 (open, after)")
    for seed in args.seeds:
        for n in args.lengths:
            tape = run(seed, n, args.gain, args.density)
            row = assay(tape)
            rows.append(dict(seed=seed, slices=n, join=assay(tape, False), **row))
            a, b, _ = row["periods"]
            on, after = row["scores"]["open"]
            off = row["scores"]["closed"][0]
            print(f"{seed:4} {n:5} {a[0] or 0:9.2f} {b[0] or 0:7.2f}"
                  f" {on:9.3f} {off:6.3f} {after:6.3f} {row['late_label']:8.3f}"
                  f"     {row['dominant'][1:]}", flush=True)
            if args.traces:
                names = [name+str(i) for name in ("sender", "join", "cutJoin", "receiver", "cut")
                         for i in range(4)]
                np.savetxt(args.out/f"{seed}-{n}.csv", tape.T, delimiter=",",
                           header=",".join(names), comments="")
    result = dict(part=PART, gain=args.gain, density=args.density, window=WINDOW, rows=rows)
    (args.out/"results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n",
                                         encoding="utf8")


if __name__ == "__main__":
    main()
