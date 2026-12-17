"""Pandora bench for branching fault sets and learned stopping."""
import json
from pathlib import Path
import random

from mendel import cajal
from .cajal_school import SEEDS, digest, offline

GOAL = "Let's give Cajal branching networks, multiple simultaneous faults and a cost for every measurement. Let him learn when he knows enough to stop investigating."
TRAIN, EXAM = 12000, 160
PRICE, HIGH = .12, .40


def worlds(seed, count, fresh=False):
    if count % 8:
        raise ValueError("Use complete sets of eight")
    rng = random.Random(seed)
    trials = []
    for _ in range(count//8):
        width = rng.choice((3, 5) if fresh else (2, 4))
        nodes = rng.sample(range(9, 25), width*3)
        specimen = dict(paths=[nodes[j::3] for j in range(3)], width=width,
                        gain=rng.uniform(.97, 1.03), noise=[rng.uniform(-.03, .03) for _ in range(4)])
        trials.extend(dict(specimen, mask=m) for m in range(8))
    if not fresh:
        rng.shuffle(trials)
    return trials


def uneven(trials, shift=1):
    """Move paths from A to C without changing the instrument calibration."""
    if shift not in (1, 2):
        raise ValueError("Move one or two paths")
    results = []
    for case in trials:
        a, b, c = case["paths"]
        results.append(dict(case, paths=[a[:-shift], b, c+a[-shift:]]))
    return results


def run(board, jobs):
    results = offline(board, jobs, branching=True)
    for job, result in zip(jobs, results, strict=True):
        for w, row in zip(job["trials"], result["rows"], strict=True):
            mask, probes, report, net = row
            if (mask != w["mask"] or report not in range(8) or
                    len({a for a, _ in probes}) != len(probes) or
                    len(probes) != job.get("cut", {}).get("count", len(probes)) or
                    abs(net - ((report == mask) - len(probes)*job["price"])) > 1e-10):
                raise ValueError("Invalid diagnosis or bill")
            for tap, value in probes:
                active = [0 if mask & (1 << j) else len(paths)/w["width"]
                          for j, paths in enumerate(w["paths"])]
                expected = sum(active) if tap == 3 else active[tap]
                if tap not in range(4) or abs(value - expected*w["gain"] - w["noise"][tap]) > 1e-10:
                    raise ValueError("Unexpected branch reading")
        if "saved" in job and not job.get("teach") and result["state"]["weights"] != job["saved"]["weights"]:
            raise ValueError("Exam changed contacts")
    return results


def summary(rows):
    return dict(correct=sum(r[0] == r[2] for r in rows),
                counts=[sum(len(r[1]) == i for r in rows) for i in range(5)],
                mean_net=round(sum(r[3] for r in rows)/len(rows), 6))


def school(seed):
    gene = cajal.branching(seed)
    board = cajal.grow(gene)
    lessons = worlds(22000+seed, TRAIN)
    exam = worlds(48000+seed, EXAM, True)
    mid = TRAIN//2
    normal = dict(trials=lessons, teach=True, price=PRICE)
    low, half, high, free = run(board, [
        normal, dict(normal, trials=lessons[:mid]), dict(normal, price=HIGH), dict(normal, price=0)])
    # Same birth, worlds and prices at evaluation for the matched controls.
    base = dict(saved=low["state"], trials=exam, price=PRICE)
    jobs = dict(live=base, costly=dict(base, saved=high["state"], price=HIGH),
                free=dict(base, saved=free["state"], price=0),
                deaf=dict(base, cut={"deaf": True}), split=dict(base, cut={"split": True}),
                erase=dict(base, cut={"erase": True}), newborn=dict(trials=exam, price=PRICE))
    for k in range(5):
        jobs[f"fixed{k}"] = dict(base, cut={"count": k})
    jobs["restore"] = base
    resumed, *runs = run(board, [dict(normal, saved=half["state"], trials=lessons[mid:]),
                                 *jobs.values()])
    if resumed["state"] != low["state"] or resumed["rows"] != low["rows"][mid:]:
        raise ValueError("Restart drift")
    results = dict(zip(jobs, runs, strict=True))
    if results["restore"] != results["live"]:
        raise ValueError("Restoration drift")
    for arm in ("deaf", "split", "erase"):
        if any(a[1][:1] != b[1][:1] for a, b in zip(runs[0]["rows"], results[arm]["rows"], strict=True)):
            raise ValueError("Changed first measurement")
    trained = dict(live=low, costly=high, free=free)
    return dict(genome=gene, board_sha256=digest(board), exam=digest(exam), restart=mid,
                training={k: digest(v["rows"]) for k, v in trained.items()},
                checkpoints={k: v["state"] for k, v in trained.items()},
                scores={k: summary(v["rows"]) for k, v in results.items()},
                transcripts={k: digest(v["rows"]) for k, v in results.items()},
                rows={k: results[k]["rows"] for k in trained}, examples=runs[0]["examples"])


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different branching request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError("Replay mismatch in "+name)
        else:
            path.write_text(json.dumps(data, allow_nan=False)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/cajal_stop.py", request=request, body="Lab",
                           hardware=False, lessons=TRAIN, exam=EXAM, seeds=SEEDS, prices=[0, PRICE, HIGH]))
    record("genome", cajal.branching())
    scores = {}
    for seed in SEEDS:
        result = school(seed)
        record(str(seed), result)
        scores[str(seed)] = result["scores"]
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)


def bench(seed, network, price, count=None, asymmetric=0):
    """Run all eight fault sets on one fresh fork with the selected school."""
    if seed not in SEEDS or (count is not None and count not in range(5)):
        raise ValueError("Invalid school or budget")
    arm = {0: "free", PRICE: "live", HIGH: "costly"}[price]
    path = Path(__file__).resolve().parents[1] / f"cajal/stopping/{seed}.json"
    pupil = json.loads(path.read_bytes())
    board = cajal.grow(cajal.branching(seed))
    if digest(board) != pupil["board_sha256"]:
        raise ValueError("Different pupil")
    job = dict(trials=worlds(1000000+abs(network), 8, True),
               saved=pupil["checkpoints"][arm], price=price)
    if asymmetric:
        job["trials"] = uneven(job["trials"], asymmetric)
    if count is not None:
        job["cut"] = dict(count=count)
    result, = run(board, [job])

    def names(mask):
        return "".join(c for i, c in enumerate("ABC") if mask & (1 << i)) or "none"

    mode = "learned stopping" if count is None else f"forced {count} probes"
    widths = "/".join(str(len(p)) for p in job["trials"][0]["paths"])
    lines = [f"Network {network}, A/B/C paths {widths}, "
             f"price {price:.2f} per probe, {mode}",
             "Faults | readings in order (sum = downstream junction)     | report | net"]
    for mask, probes, report, net in result["rows"]:
        trace = "  ".join(f"{('A', 'B', 'C', 'sum')[a]} {value:+.2f}" for a, value in probes)
        lines.append(f"{names(mask):6} | {trace or '(no measurement)':49} | {names(report):6} | {net:+.2f}")
    scores = summary(result["rows"])
    return "\n".join(lines + [f"Exact {scores['correct']}/8, mean net {scores['mean_net']:.3f}"])


def stress(folder):
    """Score paired forks on the stored checkpoints, outside model selection."""
    scores = {}
    for seed in SEEDS:
        saved = json.loads((Path(folder) / f"{seed}.json").read_bytes())["checkpoints"]["live"]
        trials = worlds(48000+seed, EXAM, True)
        jobs = [dict(trials=t, saved=saved, price=PRICE) for t in (trials, uneven(trials), uneven(trials, 2))]
        balanced, changed, severe = run(cajal.grow(cajal.branching(seed)), jobs)
        scores[seed] = dict(balanced=summary(balanced["rows"]), uneven=summary(changed["rows"]),
                            severe=summary(severe["rows"]), transcript=digest(changed["rows"]),
                            severe_transcript=digest(severe["rows"]))
    return scores


if __name__ == "__main__":
    print(json.dumps(stress("cajal/stopping"), indent=2))
