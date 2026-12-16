"""Reconstruct selected prompt histories, compare fresh and restored model reads."""

import argparse
import hashlib
import json
from pathlib import Path

from .growth import fingerprint
from .plastic import ARMS, prefix, probes, question, schedule


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def audit(folder, supplement=None):
    source_path = Path(__file__).with_name("plastic.py")
    if read(folder / "config.json")["source"] not in (
        fingerprint(source_path),
        hashlib.sha256(source_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
    ):
        raise ValueError("Check the archived version of plastic.py")
    table = {}
    for source in [folder] + ([supplement] if supplement else []):
        calls = {c["id"]: c for c in lines(source / "calls.jsonl")}
        data = lines(source / "scores.jsonl")
        extra = source != folder
        stages = ["initial", "repair", "transfer", "compressed"] + ([] if extra else ["restart"])
        arms = ["C2"] if extra else ARMS
        expected = {
            (i, s, a, k)
            for i in range(2)
            for s in stages
            for a in arms
            for k in ("old", "stable1", "stable2", "exception")
        }
        for row in data:
            order, stage, arm = row["order"], row["stage"], row["arm"]
            phase = int(stage != "initial")
            context = read(folder / f"state-{order}-{phase}.json")
            original, changed = schedule(order)
            if phase:
                original += changed[1::-1] + changed[2:]
            if original != list(map(tuple, context["rows"])):
                raise ValueError("Event order changed")
            rules = context["rules"]
            if extra:
                rules = [
                    read(source / f"reflection-{order}-{phase}.json")["result"]["text"]
                    .strip()
                    .replace("\n", " ")
                ]
            budget = 4 if stage in ("compressed", "restart") else 6
            text, trace = prefix(context["rows"], arm[0], budget, order, context["attempts"], rules)
            if trace != row["trace"]:
                raise ValueError("Different selection")
            case = tuple(row["case"])
            expected.remove((order, stage, arm, case[0]))
            if case not in probes(stage not in ("initial", "repair"), phase):
                raise ValueError("Different probe")
            call = calls[row["call"]]
            if (
                call["params"]["prompt"] != text + question(case)
                or call["text"].strip() != row["reply"]
            ):
                raise ValueError("Reply mismatch")
            if stage == "restart":
                restore = read(folder / f"restore-{order}{arm}.json")
                saved = read(folder / f"saved-{order}{arm}.json")
                if saved["text"] != text or saved["slot"]["n_saved"] != restore["n_restored"]:
                    raise ValueError("Restore mismatch")
            table[order, stage, arm, case[0]] = row["reply"]
            if str(case[3 + case[5]]) != row["expected"]:
                raise ValueError("Score mismatch")
        if expected:
            raise ValueError("Missing rows")
    results = {}
    for arm in list(ARMS) + (["C2"] if supplement else []):
        results[arm] = {}
        for stage in ["initial", "repair", "transfer", "compressed", "restart"]:
            if stage == "restart" and arm == "C2":
                continue
            flags = [
                [
                    int(table[i, stage, arm, r[0]] == str(r[3 + r[5]]))
                    for r in probes(stage not in ("initial", "repair"), stage != "initial")
                ]
                for i in range(2)
            ]
            results[arm][stage] = dict(
                total=sum(map(sum, flags)),
                by_case=list(map(sum, zip(*flags))),
                by_order=list(map(sum, flags)),
            )
    mismatches = [
        list(k)
        for k, v in table.items()
        if k[1] == "restart" and table[k[0], "compressed", *k[2:]] != v
    ]
    return {"results": results, "restart_differences": mismatches, "count": len(table)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--supplement", type=Path)
    args = p.parse_args()
    print(json.dumps(audit(args.folder, args.supplement), indent=2))
