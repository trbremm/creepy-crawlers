"""python -m descartes.discovery train | test | play WHB WHR"""
import json
import sys
import numpy as np
from .reader import learn, decide, ask, score
from .world import HERE, SYMBOLS, experience, run

SEEDS = (11, 29, 47)
WEIGHTS = HERE / "weights.json"


def print_json(obj):
    print(json.dumps(obj, indent=2))


def word(a):
    return "".join(SYMBOLS[i] for i in a)


def bits(a):
    return "".join(map(str, a))


def evaluate(w, commands, x, y):
    vote = decide(w, commands, x, y)
    assert np.array_equal(vote, -decide(w, commands, y, x))
    same = np.all(x == y, axis=1)
    assert np.all(vote[same] == 0)
    errors = np.flatnonzero(vote < 0)
    result = dict(first=int(sum(vote > 0)), second=len(errors),
                  unknown=int(sum(vote == 0)), identical=int(same.sum()))
    if len(errors):
        i = errors[0]
        result["first_reverse"] = [int(i), word(commands[i]), bits(x[i]), bits(y[i])]
    return result


def test(w):
    rng = np.random.default_rng(20261214)
    a, b, c = rng.integers(4, size=(3, 4096, 8))
    x, y, z = map(run, (a, b, c))
    result = dict(independent=evaluate(w, a, x, y),
                  shuffled=evaluate(w, np.roll(a, 1, axis=0), x, y),
                  delayed=evaluate(w, a, x, np.column_stack((np.zeros(len(x), int), x[:, :-1]))),
                  copy=evaluate(w, a, x, x), disconnected=evaluate(w, a, z, y))
    tape = np.column_stack((a[:, :4], b[:, 4:6]))
    replay = run(tape)
    active = a[:, :4].copy()
    for t in (4, 5):
        live = run(active)
        # When both displays agree this is their shared bit. After divergence,
        # choose the currently favored display, randomizing an unresolved tie.
        vote = decide(w, active, live, replay[:, :t])
        pick = np.where(vote == 0, rng.integers(2, size=len(a)), vote > 0)
        obs = np.where(pick, live[:, -1], replay[:, t-1])
        cmd = ask(w, active[:, -1], obs, rng.random((len(a), 4)))
        active = np.column_stack((active, cmd))
    random = a[:, :6]
    for name, actions in (("random", random), ("active", active)):
        result[name] = evaluate(w, actions, run(actions), replay)
    diff = np.flatnonzero(decide(w, random, run(random), replay) !=
                          decide(w, active, run(active), replay))
    if len(diff):
        i = diff[0]
        result["first_change"] = [int(i), word(random[i]), word(active[i]), word(tape[i])]
    return result


def play(weights, private, tape):
    if not private or len(private) != len(tape):
        raise ValueError("Supply equal nonempty words over HWRB")
    a, b = [np.array([[SYMBOLS.index(c) for c in s.upper()]]) for s in (private, tape)]
    x, y = run(a), run(b)
    print("action   left   right   evidence for left by seed (11, 29, 47)")
    for t in range(1, a.shape[1]+1):
        gap = [float((score(w, a[:, :t], x[:, :t])-score(w, a[:, :t], y[:, :t]))[0])
               for w in weights.values()]
        print(f"{private[t-1]:>4} {x[0,t-1]:>7} {y[0,t-1]:>7}   ", *(f"{v:+.3f}" for v in gap))


if __name__ == "__main__":
    if sys.argv[1:] == ["train"]:
        print_json({seed: learn(*experience(seed)).tolist() for seed in SEEDS})
    else:
        models = {k: np.array(v) for k, v in json.loads(WEIGHTS.read_text()).items()}
        if sys.argv[1:] == ["test"]:
            print_json({k: test(w) for k, w in models.items()})
        elif sys.argv[1] == "play":
            play(models, *sys.argv[2:])
        else:
            raise SystemExit(__doc__)
