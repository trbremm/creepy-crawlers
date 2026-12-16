"""Prepare packets and score the rhythm reader on sealed fixtures."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lantern_benchmark", HERE.parent / "creature_handoff" / "benchmark.py")
lantern = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lantern)


def cases(seed):
    rng = random.Random(seed ^ 2781)
    output = lantern.cases(seed)
    for i in range(0, len(output), 2):
        tempo = dict(short=rng.uniform(0.048, 0.083), long=rng.uniform(0.113, 0.158),
                     onset=rng.uniform(0.017, 0.092), wake=rng.uniform(0.65, 0.86))
        for scene in output[i:i + 2]:
            scene.update(tempo)
    return output


def prepare(dest, method=False):
    lantern.prepare(dest)
    (dest / "arena.cjs").rename(dest / "flight.cjs")
    for name in ("arena.cjs", "API.md"):
        shutil.copyfile(HERE / name, dest / name)
    public = cases(1386)
    dev = [public[i] for i in (0, 5)]
    (dest / "dev.json").write_text(json.dumps(dev, indent=2), encoding="utf-8")
    if method:
        shutil.copyfile(HERE / "METHOD.md", dest / "METHOD.md")
        for name in ("AGENTS.md", "SCHOOLS.md"):
            shutil.copyfile(lantern.ROOT / name, dest / f"reference-{name}")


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
    for name in ("submission", "cases", "output"):
        score.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.dest, args.method)
    elif args.command == "seal":
        with args.output.open("x", encoding="utf-8", newline="\n") as file:
            json.dump(cases(args.seed), file, indent=2)
        print(f"Holdout SHA-256 {lantern.digest(args.output)}")
    else:
        print(f"Holdout SHA-256 {lantern.digest(args.cases)}", flush=True)
        with tempfile.TemporaryDirectory() as work:
            packet_dir = Path(work) / "evaluator"
            prepare(packet_dir)
            for name in ("pilot.cjs", "sensor.cjs", "cadence.cjs", "NOTES.md"):
                source = args.submission / name
                print(f"{name} SHA-256 {hashlib.sha256(source.read_bytes()).hexdigest()}", flush=True)
                if source.suffix == ".cjs":
                    shutil.copyfile(source, packet_dir / name)
            subprocess.run(["node", packet_dir / "arena.cjs", packet_dir, args.cases.resolve(),
                            args.output.resolve()], cwd=packet_dir, check=True, timeout=180)


if __name__ == "__main__":
    main()
