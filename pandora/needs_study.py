"""Run with python -m pandora.needs_study > NEW_REPORT.jsonl. No backlog writes."""

import json
import subprocess
import sys

from .catalog import ROOT, catalog
from .hive import consult
from .introspection import compare, diagnose, read_run


def main():
    folder = ROOT / "biped/results/pandora_growth_02"
    prior = json.loads((folder / "review.json").read_bytes())
    blind = read_run(folder)
    if "--links" in sys.argv:
        entries = catalog()
        gap = {"need": "Identify local compute capabilities", "evidence": "backend unknown"}
        previous = [
            {
                "id": 11,
                "goal": "Find compatible accelerators",
                "need": "Identify local compute capabilities",
                "evidence": "GPU inventory missing",
                "state": "open",
            }
        ]
        for label, shelf, memory in (
            ("both", entries, previous),
            ("no memory", entries, []),
            ("no shelf", None, previous),
            ("neither", None, []),
            (
                "different gap",
                None,
                [
                    dict(
                        previous[0],
                        need="Measure water temperature",
                        goal="Inspect a pond",
                        evidence="No sensor reading",
                    )
                ],
            ),
        ):
            try:
                result = compare(shelf, "Inspect this runtime", gap, memory)
            except (
                OSError,
                TypeError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as exc:
                result = {"error": str(exc)}
            print(json.dumps([label, result]), flush=True)
        return
    baseline = "--baseline" in sys.argv
    target = (
        "Transmit all 8 pulses"
        if "--receipt" not in sys.argv
        else "The receiver must receive all 8 pulses"
    )

    def judge(obs):
        return diagnose(obs, baseline=baseline)

    for case, reader in (
        ("supplied", lambda: consult(prior["system"], prior["prompt"])),
        ("blind", lambda: judge(blind)),
        ("short", lambda: judge({"goal": target, "measurements": {"sent": 8, "received": 3}})),
        ("met", lambda: judge({"goal": target, "measurements": {"sent": 8, "received": 8}})),
        (
            "unknown",
            lambda: judge(
                {
                    "goal": "Measure the temperature of the pond",
                    "measurements": {"instrument": "powered on"},
                }
            ),
        ),
    ):
        if not baseline and case == "supplied":
            continue
        if "--receipt" in sys.argv and case not in ("short", "met"):
            continue
        for repeat in range(1 if "--once" in sys.argv else 3):
            try:
                result = reader()
            except (
                OSError,
                TypeError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as exc:
                result = {"error": str(exc)}
            print(json.dumps([case, repeat + 1, result]), flush=True)


if __name__ == "__main__":
    main()
