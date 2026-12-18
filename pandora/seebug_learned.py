"""Paired offline practice followed by autonomous regulation on other founders."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .retrofit import transfer_law
from .seebug_recovery import calibrate, old, worker, train, grade, walk, dna, practice, targets, challenge


def school(count=384, context=None, strength=None, offset=0, prior=None, sustain=False, transitions=False):
    state = dict(old(47), gene=dna.learned(47, True, context))
    if prior is not None:
        state["law"] = prior
    if strength is not None:
        from math import hypot
        for row in state["reader"]["keys"]:
            norm = hypot(*row)
            row[:] = [x*strength/norm for x in row]
    with worker(state) as c:
        for i in range(count):
            cue = "KM"[i % 2]
            reverse = (i // 2) % 2 == 0
            c(rehearse=True, sustain=sustain)
            for j, (stream, _) in enumerate(practice(332000+offset+i, 28)):
                replies = c(pair=stream, cue=cue)
                convention = (i // 4) % 2 == 0 if transitions and j < 2 else reverse
                wanted = targets(stream, cue, convention)[0]
                c(bits=[int(a == wanted) for a in replies])
        return c(save=True)


def pupil(seed, law, arm, context=None):
    if arm == "fixed":
        return dict(old(seed), gene=dna.recovery(seed), gauge=law)
    state = dict(old(seed), gene=dna.learned(seed, context=context))
    if arm != "blank":
        state["law"] = transfer_law(law, len(state["reader"]["keys"]), exchange=arm == "exchange")
    return state


CASES = {"weak": (11, 4911, None), "healthy": (29, 32504, None),
         "late": (29, 32504, 512), "fresh": (11, 33277, 377)}


def fork(job):
    name, arm, law, *extra = job
    seed, stream, switch = CASES[name] if not extra else extra[1]
    rows = list(practice(stream, 2048))
    state = pupil(seed, law, arm, extra[0] if extra else None)
    end, changes, mask, rewards = train(state, rows, switch)
    reverse = switch is None
    data = dict(rewards=sum(rewards), caps=sum(mask), changes=len(changes),
                first=changes[:2], active=[r["active"] for r in end["regulators"]]
                if arm == "fixed" else end["law"]["active"],
                prior=grade(end, challenge(32502, 21), reverse),
                unseen=grade(end, challenge(33278, 27), reverse))
    if arm == "learned":
        data["walk"] = walk(end, seed, reverse)
        if name == "weak":
            cut = mask.index(True)+1 if any(mask) else 1024
            half = train(state, rows[:cut])[0]
            resumed = train(half, rows[cut:])[0]
            if resumed != end:
                raise ValueError("learned restart diverged")
            data["restart"] = cut
    return name, arm, data, end


def run():
    trained = school()
    gauge = calibrate()
    results = {"school": trained}
    cases = {name: {} for name in CASES}
    jobs = [(name, arm, gauge if arm == "fixed" else trained["law"])
            for name in CASES for arm in ("learned", "blank", "exchange", "fixed")]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name, arm, data, end in pool.map(fork, jobs):
            cases[name][arm] = data
            if arm == "learned":
                results[name] = end
    return dict(results, comparison=cases)


def summary(results):
    return {name: {arm: [sum(r["prior"]), sum(r["unseen"]), r["caps"], r["rewards"]]
                   for arm, r in arms.items()} for name, arms in results["comparison"].items()}


def grow(request, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    results = run()
    records = dict(results, request=dict(request=request, operation="pandora/seebug_learned.py",
                                         body="Seebug", source="77bec66b"))
    for name, value in records.items():
        (out/f"{name}.json").write_text(json.dumps(value, indent=2, allow_nan=False)+"\n",
                                       encoding="utf-8")
    return summary(results)


def verify(folder):
    results = run()
    for name, value in results.items():
        if json.loads((Path(folder)/f"{name}.json").read_bytes()) != value:
            raise ValueError(f"{name} diverged")
    return summary(results)
