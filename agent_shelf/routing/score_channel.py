"""Replay paired replies on the original frozen routers. No inference."""
from collections import Counter
import json
import re
import sys
from channel import GRAMMAR, HOME, OLD, fresh, missed
from collect import ROLES, PREFIX
from director import NAMES, parse, replay

READERS = (*NAMES, "general")


def load_pair(folder, key, question, target):
    raw = {"free": [], "digits": []}
    stops = []
    for j, role in enumerate(ROLES):
        prompt = (f"<|im_start|>system\n{PREFIX}{role}<|im_end|>\n"
                  f"<|im_start|>user\n{question}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
        for arm in raw:
            historical = key.startswith("transfer-") and arm == "free"
            path = OLD/f"{key}-{j}.json" if historical else folder/f"{arm}-{key}-{j}.json"
            record = json.loads(path.read_text())
            assert record["prompt"] == prompt and record["tokens"] <= 12
            assert record.get("grammar") == (GRAMMAR if arm == "digits" else None)
            raw[arm].append(record["raw"])
            if arm == "digits":
                stops.append(record["stop"])
    return {arm: (key, question, target, list(map(parse, replies)), replies)
            for arm, replies in raw.items()}, stops


def status(answer, target):
    return "invalid" if answer is None else "hit" if answer == target else "wrong"


def equation(text):
    direct = parse(text)
    if direct is not None:
        return direct
    pattern = r"[0-9]+[ \t]*[+-][ \t]*[0-9]+[ \t]*=[ \t]*([0-9]+)(?:[ \t]*\n\s*\1)?"
    match = re.fullmatch(pattern, text.strip())
    return int(match[1]) if match else None


def extra_readout(fresh_result):
    rows = []
    changes = []
    for r in fresh_result["free"]["trace"]:
        if r["key"].startswith("new-0-"):
            continue
        answers = list(map(equation, r["raw"]))
        rows.append((r["key"], r["question"], r["target"], answers, r["raw"]))
        for i, new in enumerate(answers):
            if new != r["answers"][i]:
                changes.append([r["key"], READERS[i], r["raw"][i], new, r["target"]])
    assert len(rows) == 9
    print("Additional parsed answers", changes)
    return dict(changes=changes, **replay(OLD, "equation", rows))


def compare(folder, label, cases):
    pairs, stops = zip(*(load_pair(folder, *case) for case in cases))
    results = {arm: replay(OLD, label+"-"+arm, [p[arm] for p in pairs])
               for arm in ("free", "digits")}
    transitions = {role: Counter() for role in READERS}
    rescued, lost, joined = [], [], []
    for x, y in zip(results["free"]["trace"], results["digits"]["trace"], strict=True):
        assert x["orders"] == y["orders"] and x["key"] == y["key"]
        a, b = re.findall("[0-9]+", x["question"])
        for j, role in enumerate(READERS):
            src = status(x["answers"][j], x["target"])
            dst = status(y["answers"][j], y["target"])
            transitions[role][src+"->"+dst] += 1
            if dst == "wrong" and y["raw"][j].strip() in (a+b, b+a):
                joined.append([x["key"], role, x["raw"][j], y["raw"][j]])
        if x["hits"]["ceiling"] != y["hits"]["ceiling"]:
            (rescued if y["hits"]["ceiling"] else lost).append(x["key"])
    print(label, "rescued", rescued, "lost", lost)
    print(transitions)
    results.update(transitions=transitions, rescued=rescued, lost=lost, joined_inputs=joined,
                   digit_stops=Counter(s for row in stops for s in row))
    return results


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    result = {"fresh": compare(folder, "fresh", fresh()),
              "selected": compare(folder, "selected", missed())}
    result["equation"] = extra_readout(result["fresh"])
    (folder/"channel-report.json").write_text(json.dumps(result, indent=2))
