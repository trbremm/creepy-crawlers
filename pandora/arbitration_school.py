"""Train live #350 readouts and freeze paired checkpoints outside Git."""
import json
from pathlib import Path
import sys
from pandora.seebug_look import fork, genome, run, panel, digest, SEEDS


def train(root):
    root.mkdir(exist_ok=True, parents=True)
    body, _ = fork()
    for seed in SEEDS:
        board = genome.grow(genome.write(body['gene'], seed, .1, True))
        jobs = [dict(cases=panel(seed, 3100, sham, True), teach=True)
                for sham in (False, True)]
        first = run(body, board, jobs)
        assert first[0]['rows'][0]['look'] == first[1]['rows'][0]['look']
        for i, job in enumerate(jobs):
            job.update(cases=sum((panel(seed, b, bool(i), True)
                                  for b in (3200, 3300, 3400)), []),
                       saved=first[i]['state'])
        more = run(body, board, jobs)
        for n, pair in [(128, first), (512, more)]:
            out = [r['state'] for r in pair]
            (root / f'{seed}-{n}.json').write_text(json.dumps(out, allow_nan=False))
            print(seed, n, [digest(s)[:12] for s in out], flush=True)


if __name__ == '__main__':
    train(Path(sys.argv[1]))
