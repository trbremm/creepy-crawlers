"""An isolated question market for the actual Pandora analogy reader."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from . import learn
from .curiosity import Planner, investigate
from .self_study import SOURCES, laboratory

PAIRS = tuple(str(i)+str(j) for i, j in combinations(range(1, 7), 2))
GROUPS = tuple((1, *p) for p in combinations(range(2, 7), 2))
PRICES = (0, 5, 12, 20, 40)
POLICIES = ("plan", "never", "always", "ordered", "one")


def readers(entries, index):
    # Supply two independently complete triples and one optional reserve.
    phrase = SOURCES[index]
    pairs = []
    for pos in (0, 2, 4):
        for bits in (1, 2, 3):
            words = phrase.split()
            for j in (0, 1):
                if bits & 1 << j:
                    words[pos+j] = "alt"+words[pos+j]
            pairs.append([" ".join(words), "pandora.learn"])
    records = list(learn.replay(entries, pairs).items())

    def bind(group, extra=False):
        order = group + tuple(i for i in range(1, 7) if i not in group)
        routed = dict(zip(order, records[:6], strict=True))

        def probe(question):
            if question not in PAIRS:
                raise ValueError("Invalid pair")
            missing = set(map(int, question))
            routes = dict(routed[k] for k in sorted(routed) if k not in missing)
            if extra:
                routes.update(records[6:])
            result = learn.suggest(routes, phrase)
            return bool(result and result[0] == "pandora.learn")

        return probe
    return bind


def offer(planner, reader, budget=3, policy="plan"):
    target = planner.target
    def paid(k):
        if k == target:
            raise ValueError("Target requested before decision")
        return reader(k)
    committed = investigate(planner, paid, budget, policy)
    actual = reader(target)
    guess = committed["answer"]
    penalty = planner.abstain if guess is None else planner.wrong * (guess != actual)
    return dict(**committed, actual=actual, loss=penalty+committed["spent"])


def summarize(trials):
    counts = Counter(len(t["log"]) for t in trials)
    wrong = sum(t["answer"] is not None and t["answer"] != t["actual"] for t in trials)
    skipped = sum(t["answer"] is None for t in trials)
    return dict(total=len(trials), correct=len(trials)-wrong-skipped, wrong=wrong,
                abstained=skipped, probes=sum(k*v for k,v in counts.items()),
                histogram=[counts[i] for i in range(4)],
                unsupported=sum(not t["stop"]["support"] for t in trials),
                loss=sum(t["loss"] for t in trials))


def experience(entries):
    prior = readers(entries, 0)
    return [{k: prior(g)(k) for k in PAIRS} for g in GROUPS]


def study(index):
    with laboratory() as entries:
        rows = experience(entries)
        fresh = readers(entries, index)
        scores, examples = {}, {}
        for price in PRICES:
            totals = {k: [] for k in (*POLICIES, "unseen", "reserve")}
            for target in PAIRS:
                prices = {k: price for k in PAIRS if k != target}
                planner = Planner(rows, target, prices)
                for i, group in enumerate(GROUPS):
                    reader = fresh(group)
                    for policy in POLICIES:
                        result = offer(planner, reader, policy=policy)
                        totals[policy].append(result)
                        if target == "12" and policy == "plan" and i in (0, 9):
                            examples[f"{price}/{i}"] = result
                    leave_out = Planner(rows[:i]+rows[i+1:], target, prices)
                    totals["unseen"].append(offer(leave_out, reader))
                    totals["reserve"].append(offer(planner, fresh(group, True)))
            scores[str(price)] = {k: summarize(v) for k, v in totals.items()}
        return dict(prior=rows, scores=scores, examples=examples)


def main(opts):
    if opts.study or opts.verify:
        if (opts.target, opts.case, opts.price, opts.budget, opts.wrong, opts.abstain,
            opts.reserve, opts.example) != ("12", 0, 5, 3, 100, 35, False, False):
            raise ValueError("The fixed sweep cannot take individual case settings")
        if opts.study and opts.study.exists():
            raise FileExistsError("Choose a fresh report file")
        report = study(2 if opts.verify else 1)
        if opts.verify:
            if report != json.loads(opts.verify.read_bytes()):
                raise ValueError("Replay or new vocabulary diverged")
            print("Matched the report on the third vocabulary.")
        else:
            with opts.study.open("x", encoding="utf-8") as file:
                print(json.dumps(report, indent=1), file=file)
        print("price  questions  correct  wrong  abstain  total loss / 150 offers")
        for p, rows in report["scores"].items():
            r = rows["plan"]
            print(p, r["probes"], r["correct"], r["wrong"], r["abstained"], r["loss"])
        return
    with laboratory() as entries:
        rows = experience(entries)
        if opts.example:
            prior = readers(entries, 0)(GROUPS[0], True)
            rows.append({k: prior(k) for k in PAIRS})
        fresh = readers(entries, 1)
        planner = Planner(rows, opts.target, {k: opts.price for k in PAIRS if k != opts.target},
                          wrong=opts.wrong, abstain=opts.abstain)
        result = offer(planner, fresh(GROUPS[opts.case], opts.reserve), opts.budget)
        print(json.dumps(dict(target=opts.target, **result), indent=2))


def arguments(parser):
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--study", type=Path, help="run the fixed price sweep into a fresh file")
    mode.add_argument("--verify", type=Path, help="repeat the fixed sweep with fresh words")
    parser.add_argument("--target", choices=PAIRS, default="12")
    parser.add_argument("--case", type=int, choices=range(10), default=0)
    parser.add_argument("--price", type=int, default=5)
    parser.add_argument("--budget", type=int, choices=range(4), default=3)
    parser.add_argument("--wrong", type=int, default=100)
    parser.add_argument("--abstain", type=int, default=35)
    parser.add_argument("--reserve", action="store_true", help="add a hidden third source of evidence")
    parser.add_argument("--example", action="store_true", help="include one prior reserve example")
