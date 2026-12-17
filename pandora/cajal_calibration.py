"""Paired fork calibration experiment for #610. Run from the repository root."""
import json
import random
from pathlib import Path

from mendel import cajal
from .cajal_stop import EXAM, PRICE, SEEDS, TRAIN, digest, run, uneven, worlds

ROOT = Path("cajal")
ARMS = ("original", "pulse", "mixed", "shuffle")


def train(seed, board):
    rng = random.Random(610000+seed)
    lessons = worlds(22000+seed, TRAIN)
    # Keep all masks on a specimen together even after the school's shuffle.
    shifts = {}
    mixed = []
    for w in lessons:
        key = tuple(w["noise"])
        if key not in shifts:
            shifts[key] = rng.randrange(min(3, w["width"]))
        d = shifts[key]
        mixed.append(uneven([w], d)[0] if d else w)
    job = dict(trials=mixed, teach=True, price=PRICE)
    mid = TRAIN//2
    full, half = run(board, [job, dict(job, trials=mixed[:mid])])
    resumed, = run(board, [dict(job, saved=half["state"], trials=mixed[mid:])])
    assert resumed["state"] == full["state"] and resumed["rows"] == full["rows"][mid:]
    return full["state"]


def sequence(row):
    return [tap for tap, value in row[1]]


def score(rows, extra):
    taps = sum(len(r[1])+extra for r in rows)
    exact = sum(r[0] == r[2] for r in rows)
    return dict(exact=exact, taps=taps, net=round((exact-PRICE*taps)/len(rows), 6),
                sha256=digest(rows))


def panel(seed, board, original, mixed, offset):
    rng = random.Random(offset+seed+610)
    base = worlds(offset+seed, EXAM, True)
    sets = [base, uneven(base), uneven(base, 2)]
    # One intact A measurement per diagnosis with independent instrument noise.
    refs = [dict(w, mask=0, noise=[rng.uniform(-.03, .03)]*4)
            for cases in sets for w in cases]
    shuffled = refs.copy()
    rng.shuffle(shuffled)
    jobs = {}
    for d, cases in enumerate(sets):
        span = slice(d*EXAM, (d+1)*EXAM)
        for arm in ARMS:
            ref = {"pulse": refs[span], "shuffle": shuffled[span]}.get(arm)
            jobs[d, arm] = dict(trials=cases, price=PRICE,
                                saved=mixed if arm == "mixed" else original,
                                cut=dict(references=ref) if ref else {})

    def evaluate(batch):
        return {key: result["rows"] for key, result in
                zip(batch, run(board, list(batch.values())), strict=True)}

    free = evaluate(jobs)
    if offset == 48000:
        old = json.loads((ROOT/"uneven.json").read_bytes())[str(seed)]
        assert digest(free[2, "original"]) == old["severe_transcript"]
        assert free[0, "original"] == original_rows(seed)
    forced = {}
    for (d, arm), job in jobs.items():
        cut = job["cut"]
        forced[d, arm, "three"] = dict(job, cut=dict(cut, count=3-int(bool(cut))))
        for mode, source in [("replay", d), ("symmetric_order", 0)]:
            seq = list(map(sequence, free[source, "original"]))
            forced[d, arm, mode] = dict(job, cut=dict(cut, sequences=seq))
    locked = evaluate(forced)
    output = {}
    for (d, arm), job in jobs.items():
        extra = int(bool(job["cut"]))
        rows = free[d, arm]
        result = dict(free=score(rows, extra))
        for mode in ("three", "replay", "symmetric_order"):
            key = d, arm, mode
            fixed = locked[key]
            if mode != "three":
                assert list(map(sequence, fixed)) == forced[key]["cut"]["sequences"]
            result[mode] = score(fixed, extra)
        assert result["three"]["taps"] == 3*EXAM
        replay = locked[d, arm, "replay"]
        if arm == "original":
            assert replay == rows
        pairs = list(zip(map(sequence, free[0, arm]), map(sequence, rows)))
        result.update(changed_order=sum(a != b for a, b in pairs),
                      changed_count=sum(len(a) != len(b) for a, b in pairs),
                      different_tap=sum(any(i != j for i, j in zip(a, b)) for a, b in pairs))
        output.setdefault(str(d), {})[arm] = result
    return output


def original_rows(seed):
    return json.loads((ROOT/f"stopping/{seed}.json").read_bytes())["rows"]["live"]


def study():
    results = {}
    for seed in SEEDS:
        saved = json.loads((ROOT/f"stopping/{seed}.json").read_bytes())
        board = cajal.grow(cajal.branching(seed))
        assert digest(board) == saved["board_sha256"]
        mixed = train(seed, board)
        results[seed] = dict(checkpoint=digest(mixed))
        for name, offset in [("prior", 48000), ("fresh", 6100000)]:
            results[seed][name] = panel(seed, board, saved["checkpoints"]["live"], mixed, offset)
    return results


if __name__ == "__main__":
    print(json.dumps(study(), indent=2))
