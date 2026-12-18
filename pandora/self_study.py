"""Run Pandora's own recall ports in disposable offline laboratories."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

from . import growth, learn
from .cognition import challenge, compress, describe, effect, grade, hive, learn as induce, remedies, undo

FIELDS = ["change case", "pad spaces", "append question mark", "reverse order", "replace member"]
SOURCES = ["nebula quartz lily amber prism willow",
           "orchid basalt comet coral meadow dune",
           "lantern marble cedar garnet violet elm"]
PORTS = ("phrase", "menu", "analogy")


def change(items, mask):
    result = list(items)
    if mask & 16:
        result[-1] = "quasar"
    if mask & 8:
        result.reverse()
    if mask & 4:
        result[-1] += "?"
    if mask & 2:
        result = [" "+s+" " for s in result]
    if mask & 1:
        result = [s.upper() for s in result]
    return result


@contextmanager
def settings(**values):
    before = {k: os.environ.get(k) for k in values}
    try:
        os.environ.update(values)
        yield
    finally:
        for key, value in before.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@contextmanager
def laboratory():
    with tempfile.TemporaryDirectory() as home:
        with settings(PANDORA_NEEDS_DB=str(Path(home)/"isolated.sqlite3"),
                        PANDORA_GROWTH="1"):
            yield growth.catalog()


def supplier(entries, port, index, *, extra=False, off=False):
    phrase = SOURCES[index]
    items = phrase.split()
    if port == "phrase":
        target = "pandora.learn"
        if not off:
            growth.teach(entries, phrase, target)

        def probe(mask):
            query = " ".join(change(items, mask))
            with settings(PANDORA_GROWTH="0" if off else "1"):
                answer, _ = growth.interact(entries, query)
            return answer.startswith(target+" |")
        return probe
    if port == "menu":
        # Stub the list producer only. Selection, identity, persistence and recall are real.
        fake = dict.fromkeys(items)
        if not off:
            with patch.object(growth, "reply", return_value=("results", ())):
                growth.interact(fake, "1", items)

        def probe(mask):
            options = change(items, mask)
            with patch.object(growth, "reply", return_value=("results", options)):
                text, returned = growth.interact(fake, "tools")
            if returned != options:
                raise ValueError("Reordered by the reader")
            return f"({items[0]})." in text
        return probe
    if port != "analogy":
        raise ValueError("Unknown port")
    pairs = []
    for pos in range(0, 6 if extra else 4, 2):
        for bits in (1, 2, 3):
            words = items.copy()
            for j in (0, 1):
                if bits & (1 << j):
                    words[pos+j] = "alt"+words[pos+j]
            pairs.append([" ".join(words), "pandora.learn"])
    routes = {} if off else learn.replay(entries, pairs)

    def probe(mask):
        reduced = {key: value for i, (key, value) in enumerate(routes.items())
                   if not mask & (1 << i)}
        result = learn.suggest(reduced, phrase)
        return bool(result and result[0] == "pandora.learn")
    return probe


def fields(port):
    return [f"withdraw {i+1}" for i in range(5)] if port == "analogy" else FIELDS


def build():
    studies = {}
    with laboratory() as entries, hive() as ask:
        for port in PORTS:
            observe = supplier(entries, port, 0)
            active = induce(fields(port), observe, ask)
            n = len(active["history"])
            controls = {strategy: induce(fields(port), observe, ask, strategy=strategy, budget=n)
                        for strategy in ("ordered", "repeat")}
            final = challenge(active, observe)
            # Charge the challenge against extra probes for both baselines too.
            budget = len(final["history"])
            extended = {s: induce(fields(port), observe, ask, strategy=s, budget=budget)
                        for s in controls}
            studies[port] = dict(active=active, controls=controls, final=final,
                                 extended=extended, explanation=describe(final["rule"], fields(port)))
        observe = supplier(entries, "analogy", 0, extra=True)
        studies["redundant"] = challenge(induce(fields("analogy"), observe, ask), observe)
    return studies


def exam(studies, index):
    with laboratory() as entries:
        results = {}
        for port in PORTS:
            row = studies[port]
            probe = supplier(entries, port, index)
            truth = [probe(i) for i in range(32)]
            rule = row["final"]["rule"]
            forecasts = [effect(rule, m) for m in range(32)]
            scores = {k: grade(v["forecast"], truth) for k, v in row["controls"].items()}
            scores.update({"extended_"+k: grade(v["forecast"], truth)
                           for k, v in row["extended"].items()})
            for label, study in row["extended"].items():
                same_reader = compress(study["history"])
                scores["compressed_"+label] = grade(
                    [effect(same_reader, i) for i in range(32)], truth)
            scores.update(first=grade(row["active"]["forecast"], truth),
                          challenged=grade(forecasts, truth))
            if port != "analogy":
                other = studies["menu" if port == "phrase" else "phrase"]
                scores["swap"] = grade(other["final"]["forecast"], truth)
            else:
                extra = supplier(entries, port, index, extra=True)
                new = [extra(i) for i in range(32)]
                scores["stale"] = grade(forecasts, new)
                scores["relearned"] = grade(studies["redundant"]["forecast"], new)
            results[port] = dict(truth=truth, scores=scores, repairs=remedies(rule, truth, probe))
    with laboratory() as entries:
        for port in PORTS:
            disconnected = supplier(entries, port, index, off=True)
            results[port]["withoutExamples"] = sum(disconnected(i) for i in range(32))
    return results


def run(folder, verify=False):
    folder = Path(folder)
    path = folder / "study.json"
    if verify:
        saved = json.loads(path.read_bytes())
        if saved["studies"] != build():
            raise ValueError("Investigation changed")
        if saved["exam"] != exam(saved["studies"], 1):
            raise ValueError("Replay diverged")
        studies = saved["studies"]
        tests = exam(studies, 2)
        for port in PORTS:
            if tests[port] != saved["exam"][port]:
                raise ValueError("Fresh material changed the response at "+port)
    else:
        folder.mkdir(parents=True, exist_ok=False)
        studies = build()
        tests = exam(studies, 1)
        path.write_text(json.dumps(dict(studies=studies, exam=tests), indent=1)+"\n", encoding="utf-8")
    for port in PORTS:
        item, test = studies[port], tests[port]
        scores = test["scores"]
        print(port, item["explanation"])
        print("  probes", len(item["final"]["history"]), "first", scores["first"]["correct"],
              "challenged", scores["challenged"]["correct"], "/ 32",
              "without examples", test["withoutExamples"])
        repairs = test["repairs"]
        print("  restored", sum(r["restored"] for r in repairs), "of", len(repairs),
              "same-cost control", sum(r.get("controlRestored", False) for r in repairs))
        if (scores["challenged"]["correct"] != 32 or test["withoutExamples"]
                or any(not r["restored"] or r["cheaper"] for r in repairs)):
            raise ValueError("Keep the question open at "+port)
    if verify:
        print("Replayed and checked on a third set.")
    return tests


def try_case(folder, port, mask):
    """Apply a saved explanation to a disposable operation, without dispatching tools."""
    if port not in PORTS or not 0 <= mask < 32:
        raise ValueError("Choose phrase, menu or analogy and a mask from 0 to 31")
    saved = json.loads((Path(folder)/"study.json").read_bytes())
    rule = saved["studies"][port]["final"]["rule"]
    if not isinstance(rule, list) or len(rule) > 32 or any(type(x) is not int or
                                                           not 0 <= x < 32 for x in rule):
        raise ValueError("Invalid rule")
    change = undo(rule, mask)
    def names(value):
        return [name for i, name in enumerate(fields(port)) if value & (1 << i)]
    with laboratory() as entries:
        probe = supplier(entries, port, 2)
        record = dict(port=port, applied=names(mask), predicted=effect(rule, mask),
                      observed=probe(mask), undo=None if change is None else names(change),
                      after=None if change is None else probe(mask ^ change))
    print(json.dumps(record, indent=2))
    return record
