"""One learned eligibility decision at a time in Ouroboros's post-silence search."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from basis.language import network
from cambrian.inquiry import Scientist
from ouroboros.question import investigate, words
from scavenger.grow import HERE, choose, compiled, scores
from scavenger.transfer import stream


def fixture():
    live, first, tests = investigate()
    assert live == ("still", 4, 5, 6) and first == "100000"
    saved = json.loads((HERE.parent / "ouroboros/evidence.json").read_text())
    cells = saved["examples"]["echo"]["child"]["genome"]["cells"]
    echo = network(cells, "x", {"pick": saved["grammar"]["gates"]["pick"]["table"]})

    def predict(word):
        row = {"still": "0"*len(word)}
        for depth in range(1, 7):
            word = "".join(map(str, stream(echo, "x", map(int, word))))
            row[depth] = word
        return row

    assert all(predict(w) == row for w, row in tests.items())
    tests.update({w: predict(w) for w in words(7)})
    # Only the surviving hypotheses reach the selector.
    traces = {w: tuple(row[k] for k in live) for w, row in tests.items()}
    columns = {w: tuple(int(y[-1]) for y in row) for w, row in traces.items()}
    return live, traces, columns


def subject(k, word):
    if k == "still":
        return "0"*len(word)
    if isinstance(k, int):
        return ("0"*k + word)[:len(word)]
    return "".join(str(int(word[:i].endswith(k))) for i in range(1, len(word)+1))


def frozen():
    raw = (HERE / "v1.json").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == "9037ee28b7b9d341161c0d91e83681f9e99c892d56ca0b06a684f65795ed8873"
    f = json.loads(raw)["frozen"]
    four, steps = scores(f["genome"])
    assert steps == 68
    return {4: four, 2: compiled(f["pair"])}


def main():
    live, traces, columns = fixture()
    menus = {n: words(n) for n in (6, 7)}
    full = {w: dict(zip(live, row)) for w, row in traces.items()}
    last = {w: dict(zip(live, row)) for w, row in columns.items()}

    def run(target, gates, terminal=False, offsets=(0, 0)):
        rows = last if terminal else full
        mind = Scientist(live)
        path = []
        for n, offset in zip((6, 7), offsets):
            menu = menus[n]
            order = menu[offset:] + menu[:offset]
            if gates == "fixed":
                word = {6: "110000", 7: "1000000"}[n]
                assert word in order
            elif gates == "native":
                # Preserve the identical tie order by giving Scientist ordered indices.
                options = dict(enumerate(rows[w] for w in order))
                index = mind.choose(options, dict.fromkeys(options, n))
                if index is None:
                    break
                word = order[index]
            else:
                indices = tuple(live.index(k) for k in mind.live)
                word = choose(columns, indices, order, gates)
            answer = subject(target, word)
            observed = int(answer[-1]) if terminal else answer
            left = mind.observe(rows[word], observed)
            path.append([word, observed, left])
            if len(left) < 2:
                break
        status = ("empty" if not mind.live else "tie" if len(mind.live) > 1
                  else "correct" if mind.live == (target,) else "wrong")
        return {"target": target, "status": status, "path": path}

    def report(gates, terminal=False, targets=live, offsets=((0, 0),), save=True):
        counts = Counter()
        paths = []
        for pair in offsets:
            for k in targets:
                event = run(k, gates, terminal, pair)
                path = event["path"]
                counts[event["status"]] += 1
                counts["probes"] += len(path)
                counts["ticks"] += sum(len(w) for w, _, _ in path)
                counts["first_unique"] += int(len(path[0][2]) == 1)
                if save:
                    paths.append(event)
        return {"counts": dict(counts), "paths": paths}

    cut = report({})
    assert cut["counts"]["tie"] == 4
    method = frozen()
    wrong = {n: dict(zip(table, list(table.values())[1:] + list(table.values())[:1]))
             for n, table in method.items()}
    arms = {"cut": {}, "method": method, "native": "native", "fixed": "fixed", "shift": wrong,
            "restored": frozen(), "four_only": {4: method[4]}, "pair_only": {2: method[2]}}
    # All six-bit first positions. Seven-bit predictions depend only on the first
    # three bits. Each distinct block begins at a multiple of sixteen.
    rotations = [(a, b) for a in range(64) for b in range(0, 128, 16)]
    output = {"live": live, "probe": {"110000": traces["110000"]}}
    for label, kwargs in [
            ("trace", {}), ("terminal", {"terminal": True}),
            ("outside", {"targets": words(5)}),
            ("rotated", {"offsets": rotations, "save": False})]:
        data = {arm: report(gates, **kwargs) for arm, gates in arms.items()}
        assert data["restored"] == data["method"]
        output[label] = data
        print(label)
        for arm, result in data.items():
            print(arm, result["counts"])
    assert output["trace"]["cut"] == cut
    assert output["trace"]["fixed"] == output["trace"]["method"]
    fixed = {label: output[label].pop("fixed")
             for label in ("trace", "terminal", "outside", "rotated")}
    save("evidence.json", output)
    save("fixed.json", fixed)


def save(filename, report):
    path = Path(__file__).with_name(filename)
    data = json.dumps(report, indent=2) + "\n"
    if path.exists():
        assert path.read_text() == data
    else:
        path.write_text(data)


if __name__ == "__main__":
    main()
