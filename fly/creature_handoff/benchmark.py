"""Prepare worker packets, seal cases and score a frozen submission."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def cases(seed):
    rng = random.Random(seed)
    result = []
    for checkpoint in (1, 2, 3):
        for variant, contrast in enumerate((0.65, 1.0)):
            world = dict(seed=checkpoint, contrast=contrast, yaw=rng.uniform(-3, 3),
                         gap=rng.uniform(0.17, 0.25), angle=rng.uniform(0.37, 0.75),
                         drift=rng.uniform(-0.035, 0.035), wake=rng.uniform(0.30, 0.60),
                         kick=rng.uniform(0.12, 0.24), clutter=(checkpoint + variant) % 2 == 0,
                         period=rng.uniform(0.075, 0.14), phase=rng.uniform(0, 0.1))
            result.extend(dict(world, side=side) for side in (-1, 1))
    return result


def prepare(dest, method=False):
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([sys.executable, HERE.parent / "pair_assembly" / "prepare.py", work],
                       check=True)
        work = Path(work)
        for name in ("adder.js", "fly_parts.js", "fly_calib.js"):
            shutil.copyfile(work / name, dest / name)
        with (dest / "body.cjs").open("w", encoding="utf-8") as file:
            file.write((work / "body.cjs").read_text(encoding="utf-8"))
            file.write("\nmodule.exports.ommatidia = ommatidia;\n"
                       "module.exports.makeEye = seed => new Eye(P.seeds[seed].eye);\n")
    for name in ("API.md", "arena.cjs"):
        shutil.copyfile(HERE / name, dest / name)
    dev = [
        dict(seed=1, side=-1, contrast=1.0, yaw=0.1, gap=0.18, angle=0.42,
             drift=0.02, wake=0.4, kick=0.14, clutter=False, period=0.10, phase=0.023),
        dict(seed=3, side=1, contrast=0.75, yaw=-0.7, gap=0.23, angle=0.63,
             drift=-0.01, wake=0.5, kick=0.19, clutter=True, period=0.13, phase=0.09),
    ]
    (dest / "dev.json").write_text(json.dumps(dev, indent=2), encoding="utf-8")
    if method:
        shutil.copyfile(HERE / "METHOD.md", dest / "METHOD.md")
        for name in ("AGENTS.md", "SCHOOLS.md"):
            shutil.copyfile(ROOT / name, dest / f"reference-{name}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    packet = commands.add_parser("prepare")
    packet.add_argument("dest", type=Path)
    packet.add_argument("--method", action="store_true")
    seal = commands.add_parser("seal")
    seal.add_argument("output", type=Path)
    seal.add_argument("--seed", type=int, required=True)
    score = commands.add_parser("score")
    score.add_argument("submission", type=Path)
    score.add_argument("cases", type=Path)
    score.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.dest, args.method)
    elif args.command == "seal":
        with args.output.open("x", encoding="utf-8", newline="\n") as file:
            json.dump(cases(args.seed), file, indent=2)
        print(f"Holdout SHA-256 {digest(args.output)}")
    else:
        print(f"Holdout SHA-256 {digest(args.cases)}", flush=True)
        for name in ("pilot.cjs", "sensor.cjs", "NOTES.md"):
            print(f"{name} SHA-256 {digest(args.submission / name)}", flush=True)
        with tempfile.TemporaryDirectory() as work:
            packet_dir = Path(work) / "evaluator"
            prepare(packet_dir)
            for name in ("pilot.cjs", "sensor.cjs"):
                shutil.copyfile(args.submission / name, packet_dir / name)
            subprocess.run(["node", packet_dir / "arena.cjs", packet_dir, args.cases.resolve(),
                            args.output.resolve()], cwd=packet_dir, check=True, timeout=120)


if __name__ == "__main__":
    main()
