"""Run python -B -m pandora.lesson_growth to check the frozen report."""
import argparse
import json
from pathlib import Path
import random
import subprocess

from mendel import genesis

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "genesis/lesson-growth.json"
SEEDS = [101, 103, 107]
ARMS = ["fixed", "spare", "recruit", "shuffled", "cut"]


def run(mesh, arms):
    paths = ["pandora/lesson_growth.mjs", "volumes/lesson_growth.mjs",
             "volumes/genesis.mjs", "volumes/voice.mjs"]
    return json.loads(subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read="+p for p in paths], paths[0]],
        input=json.dumps(dict(mesh=mesh, arms=arms)).encode(), cwd=ROOT, timeout=60))


def trial(seed):
    rng = random.Random(seed)
    families = json.loads((ROOT / "genesis/slice.json").read_bytes())["families"]
    links = [None]*24
    ports = rng.sample(range(24), 24)
    hubs = rng.sample(range(50, 75), 4)
    for i, family in enumerate(families):
        for j, _ in enumerate(rng.sample(family["members"], 6)):
            links[ports[6*i+j]] = hubs[i]
    card = genesis.write(links)
    mesh = genesis.grow(card)
    if genesis.audit(card, mesh) != links:
        raise AssertionError("Mendel wiring mismatch")
    saved = {}
    scenes = [dict(cue=p, start=0, direction=1) for p in ports]
    for phase, n in [("common", 0), ("conflict", 2), ("redundant", 1)]:
        answers = [(i//6 % 2) ^ int(i % 6 < n) for i in range(24)]
        rounds = []
        for epoch in range(7):
            order = rng.sample(range(24), 24)
            shuffle = sum([rng.sample(ports[i:i+6], 6) for i in range(0, 24, 6)], [])
            rounds.append((order, shuffle))
        requests = []
        for arm in ARMS:
            practice = []
            for order, shuffle in rounds[:-1]:
                addresses = shuffle if arm == "shuffled" else ports
                practice.extend([scenes[i], addresses[i], [1-answers[i], answers[i]]] for i in order)
            addresses = rounds[-1][1] if arm == "shuffled" else ports
            requests.append(dict(arm=arm, saved=saved.get(arm), practice=practice,
                                 exam=list(zip(scenes, addresses))))
        records = run(mesh, requests)
        restored = run(mesh, [dict(req, saved=row["state"], practice=[])
                              for req, row in zip(requests, records)])
        if restored != records:
            raise AssertionError("Fresh worker diverged")
        for arm, rec in zip(ARMS, records):
            state = saved[arm] = rec["state"]
            correct = [v == a*3 for v, a in zip(rec["picks"], answers)]
            yield dict(seed=seed, arm=arm, phase=phase, correct=sum(correct), total=24,
                       exceptionCorrect=sum(c for i, c in enumerate(correct) if i % 6 < n),
                       exceptions=4*n, contacts=len(state["contacts"]),
                       bytes=len(json.dumps(state, separators=(",", ":")).encode()),
                       cutCorrect=sum(v == a*3 for v, a in zip(rec["ablated"], answers)),
                       familyWaves=rec["family"], directWaves=rec["direct"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="write to a fresh file instead of verifying")
    args = parser.parse_args()
    rows = [row for seed in SEEDS for row in trial(seed)]
    report = dict(seeds=SEEDS, rows=rows, checks=dict(freshWorker=True, auditedGenome=True),
                  practicePerBlock=144, contactsUnit="extra sites with two weights and counter",
                  bytesUnit="JSON checkpoint without mesh")
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            print(json.dumps(report, indent=2), file=f)
    elif report != json.loads(REPORT.read_bytes()):
        raise SystemExit("Report mismatch")
    print("seed phase arm correct/24 exceptions contacts bytes cut family direct")
    for row in rows:
        print(*(row[k] for k in ("seed", "phase", "arm", "correct", "exceptionCorrect",
                                  "contacts", "bytes", "cutCorrect", "familyWaves", "directWaves")))


if __name__ == "__main__":
    main()
