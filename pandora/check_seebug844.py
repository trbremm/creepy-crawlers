"""Bounded #844 check. Run with a fresh directory, or --exam to reuse checkpoints."""
import argparse
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from . import arbitration_school as school
from .arbitration_live import grid
from .arbitration_score import sensitivity
from .seebug_look import HERE, digest, fork, genome, run, summary

SEEDS = (419, 523)


def check(root, body, seed, n):
    board = genome.grow(genome.write(body["gene"], seed, .1, True))
    states = json.loads((root / f"{seed}-{n}.json").read_bytes())
    cases = [[w for w in grid(seed, sham) if w["layout"] < 8]
             for sham in (False, True)]
    jobs = [dict(cases=worlds, saved=state)
            for worlds, state in zip(cases, states, strict=True)]
    live, sham, never, sham_never = run(body, board, jobs + [
        dict(job, forced=[False] * len(job["cases"])) for job in jobs])
    assert [r["eye"] for r in live["rows"]] == [r["eye"] for r in sham["rows"]]
    inputs = [[0, 1 + r["start"]["memory"][0], 1 + r["start"]["impression"], 5 * w["fee"]]
              for r, w in zip(live["rows"], cases[0], strict=True)]
    files = ["pandora/arbitration.mjs", "volumes/cajal_stop.mjs", "volumes/voice.mjs"]
    data = dict(board=board["pupil"], states=states, inputs=inputs)
    out = json.loads(subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read=" + f for f in files], files[0]],
        cwd=HERE, input=json.dumps(data).encode()))
    assert out[2] == [[0, 0, 0, 0, 0], [6, 0, 0, 0, 0]]
    for i, (actual, locked) in enumerate(((live, never), (sham, sham_never))):
        rows = actual["rows"]
        assert not any(r["look"] for r in locked["rows"])
        samples = out[i]["samples"]
        for r, sample in zip(rows, samples, strict=True):
            start = r["start"]
            assert sample[0] == [start["action"], *[start["loads"][j] for j in (0, 4, 5, 6)]]
        boundary = out[i].get("boundary")
        switch = None
        if boundary:
            scan = boundary["scan"]
            switch = (scan[1][0] == 0) != (scan[3][0] == 0)
        print(json.dumps(dict(seed=seed, n=n, sham=bool(i), state=digest(states[i]),
                              actual=summary(rows, cases[i]),
                              never=summary(locked["rows"], cases[i])["loss"],
                              impulse=sensitivity(samples), constructed=switch),
                         allow_nan=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--exam", action="store_true")
    args = parser.parse_args()
    if not args.exam:
        args.root.mkdir()
        with patch.object(school, "SEEDS", SEEDS):
            school.train(args.root)
    body, _ = fork()
    for seed in SEEDS:
        for n in (128, 512):
            check(args.root, body, seed, n)
