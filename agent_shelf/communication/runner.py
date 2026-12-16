import argparse
import hashlib
import json
import time
from contextlib import nullcontext
from pathlib import Path

from .cards import cards
from .cases import SPLITS, generate, replay, task
from .experiments import adapt, evolve, probe, summary
from .live import chat_prompt, session, trial
from .protocol import GENES, dialect_replay, languages, transmit
from .school import MODES, collect
from .workflow import shadow


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def replay_trial(row, calls):
    """Reconstruct the late boundary using the archived responses in call order."""
    remaining = iter(calls)

    def replay_call(system, message, limit=48, grammar=None):
        stored = next(remaining)
        params = stored["params"]
        prompt = chat_prompt(system, message)
        if (params.get("grammar"), params["n_predict"], params["prompt"]) != (
            grammar,
            limit,
            prompt,
        ):
            raise ValueError("Archived prompt differs from the declared school")
        return stored

    rebuilt = trial(row["case"], row["mode"], replay_call)
    if next(remaining, None) is not None or any(row[k] != rebuilt[k] for k in row):
        raise ValueError("School packet cannot be reproduced")


def audit(out):
    rows = lines(out / "rows.jsonl")
    calls = lines(out / "calls.jsonl") if (out / "calls.jsonl").exists() else []
    by_key = {r["key"]: r for r in calls}
    if not rows or len(calls) != len(by_key):
        raise ValueError("Missing trials or duplicate calls")
    config = read(out / "config.json")
    if config["command"] == "school":
        expected = [
            (c["id"], mode)
            for split in SPLITS
            for c in generate(split, config["limit"])
            for mode in config["modes"]
        ]
        if expected != [(r["case"]["id"], r["mode"]) for r in rows]:
            raise ValueError("Incomplete school matrix")
    for r in calls:
        if hashlib.sha256(json.dumps(r["params"]).encode()).hexdigest() != r["key"]:
            raise ValueError("Changed model request")
    for row in rows:
        if task(row["case"]) != (row["questions"], row["expected"]):
            raise ValueError("Question or answer key changed")
        if row["calls"]:
            used = [by_key[k] for k in row["calls"]]
            if config["command"] == "school":
                replay_trial(row, used)
            if (
                used[-1]["answer"].split() != row["answers"]
                or sum(r["inputs"] + r["outputs"] for r in used) != row["tokens"]
            ):
                raise ValueError("Transcript mismatch")
    return {
        "groups": summary(rows),
        "actual_calls": len(calls),
        "logical_calls": sum(len(r["calls"]) for r in rows),
        "logical_cost": sum(r["tokens"] for r in rows),
        "actual_tokens": sum(r["inputs"] + r["outputs"] for r in calls),
        "models": sorted({r["model"] for r in calls}),
        "records": len(rows),
    }


def paired_replay(out, budget):
    """Train and evaluate a directed template selector using saved answers only."""
    data = lines(out / "rows.jsonl")
    lookup = {(r["case"]["id"], r["mode"]): r for r in data}
    cases = {
        s: [r["case"] for r in data if r["mode"] == "D" and r["case"]["split"] == s] for s in SPLITS
    }
    compared = []

    def run(c, t, label):
        row = dict(lookup[c["id"], t], mode=label, template=t)
        if c["split"] == "transfer":
            compared.append(row)
        return row

    result = adapt(*cases.values(), run, out, budget, replay=True)
    result["transfer"] = summary(compared)
    save(out / "paired.json", compared)
    return result


def finish(out, details):
    report = audit(out)
    config = read(out / "config.json")
    if config["command"] == "school":
        details["paired_replay"] = paired_replay(out, config["budget"])
    details["dialect_replay"] = dialect_replay()
    details["board_cards"] = cards()
    save(out / "report.json", report)
    save(out / "experiment.json", details)
    save(
        out / "manifest.json",
        {p.name: digest(p) for p in out.iterdir() if p.suffix in (".json", ".jsonl")},
    )
    return report


def verify(out):
    files = read(out / "manifest.json")
    if not {"rows.jsonl", "experiment.json", "config.json", "report.json"} <= files.keys():
        raise ValueError("Incomplete manifest")
    for name, value in files.items():
        if Path(name).name != name or digest(out / name) != value:
            raise ValueError(f"Changed artifact {name}")
    report = audit(out)
    if report != read(out / "report.json"):
        raise ValueError("Scores changed")
    if (out / "seams.json").exists():
        seams = read(out / "seams.json")
        for r in (
            read(out / "paired.json")
            if (out / "paired.json").exists()
            else lines(out / "rows.jsonl")
        ):
            if r["mode"] == "restart":
                edge = r["case"]["family"] + "/sender>reader"
                if r.get("template", r.get("genome")) != seams[edge]["template"]:
                    raise ValueError("Restart chose a different template")
    return report


def execute(args):
    out = args.out
    if args.limit is not None and args.limit < 1:
        raise ValueError("Limit must be positive")
    if args.command == "school" and args.reference:
        raise ValueError("School requires local inference. Use replay for saved trials.")
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    config = {
        "command": args.command,
        "limit": args.limit,
        "budget": args.budget,
        "splits": SPLITS,
        "backend": "reference symbols" if args.reference else "local Qwen tokens",
        "genes": GENES,
        "modes": MODES,
        "pilot": args.limit is not None,
        "prediction": "Explicit bindings improve value retention. Reject on transfer losses.",
        "threshold": "5 points at equal or lower cost or 20% cheaper without loss. No family loses over 5 points.",
        "versions": {p.name: digest(p) for p in Path(__file__).parent.glob("*.py")},
    }
    save(out / "config.json", config)
    if args.command == "school":
        collect(out, args.limit)
        details = {"archive": replay(), "modes": MODES}
    else:
        dev, validation, transfer = [list(generate(s, args.limit)) for s in SPLITS]
        with (
            nullcontext(None) if args.reference else session(out) as call,
            (out / "rows.jsonl").open("x") as log,
        ):

            def run(c, g, label, hint=""):
                row = transmit(c, g, call, hint)
                row.update(mode=label, genome=g)
                print(json.dumps(row), file=log, flush=True)
                return row

            if args.command == "probe":
                details = probe(dev + validation + transfer, run)
            elif args.command == "adapt":
                details = adapt(dev, validation, transfer, run, out, args.budget)
            elif args.command == "evolve":
                details = evolve(dev, validation, args.limit, run)
                details["eligible"] = (
                    not args.reference
                    and args.limit is None
                    and all(search["passed"] for search in details["searches"])
                )
            else:
                details = {"decisions": shadow(dev, validation, transfer, run)}
        details["language_audit"] = languages(transfer)
    details["seconds"] = time.monotonic() - start
    return finish(out, details)


def arguments(parser):
    parser.add_argument(
        "command",
        choices=["replay", "school", "probe", "adapt", "evolve", "cycle", "verify", "grow-context"],
    )
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--events", help="grow-context JSONL file or - for continuous input")
    parser.add_argument("--parent", type=Path, help="Resume a trusted local context checkpoint")
    parser.add_argument("--probe", type=Path, help="Single held-out JSON question and answer")
    parser.add_argument("--limit", type=int, help="Pilot records per family per split")
    parser.add_argument(
        "--budget", type=int, default=512, help="Mean validation cost ceiling for paired templates"
    )
    parser.add_argument(
        "--reference", action="store_true", help="Exercise protocol with deterministic symbols only"
    )


def main(args=None):
    if args is None:
        parser = argparse.ArgumentParser(description="Local hive communication school")
        arguments(parser)
        args = parser.parse_args()
    if args.command == "grow-context":
        from .growth import run

        return run(args)
    if args.command == "replay":
        print(json.dumps({"timing": replay(), "dialects": dialect_replay()}, indent=2))
        return 0
    if args.command == "verify":
        if not args.directory:
            raise ValueError("Provide the run directory")
        if (args.directory / "head.json").exists():
            from .growth import inspect

            print(json.dumps(inspect(args.directory), indent=2))
            return 0
        report = verify(args.directory)
    else:
        if not args.out:
            raise ValueError("Provide --out NEW_DIRECTORY")
        report = execute(args)
    print(json.dumps({k: v for k, v in report.items() if k != "groups"}))
    return 0
