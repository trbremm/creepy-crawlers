"""Reproduce #811 from local Git, then compare equal trailing silence."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

REV = "b774c6cb1eb4805206f45b9192d3dc3a79f9495e"
FILES = ["ouroboros/meal.py", "ouroboros/meal.mjs", "pandora/eat.py",
         "pandora/__init__.py", "pandora/catalog.py", "mendel/*.py", "volumes/*.py",
         "genome/*.json", "volumes/t1_geometry.json", "docs/memory/parts.js", "docs/fly/*.js",
         "volumes/ouro_temporal.mjs", "volumes/voice.mjs", "genesis/slice.json"]


def compare():
    from ouroboros import meal
    from unittest.mock import patch

    for seed in meal.SEEDS:
        calls = []

        def observe(board, jobs):
            answers = original(board, jobs)
            calls.append((board, jobs, answers))
            return answers

        original = meal.worker
        with patch.object(meal, "worker", observe):
            scores = meal.study(seed)
        meal.check(seed, scores)
        (board, training, _), (_, recall, results) = calls
        separated, joined, *_, front = [job["stream"] for job in training]
        silence = [None] * 28
        assert len(joined) == 56 and None not in joined
        assert separated == [x for i in range(0, 56, 2) for x in (*joined[i:i+2], None)]
        assert front == silence + joined
        tail = joined + silence
        assert len(tail) == len(front) == len(separated) == 84
        contacts, = original(board, [dict(stream=tail)])
        answers, = original(board, [dict(contacts=contacts, queries=recall[0]["queries"])])
        assert len(answers) == len(results[0]) == 33
        # The archived checks above establish both separated hops against the fact key.
        scores["tail"] = [sum(a[i] == b[i] for a, b in zip(answers[:24], results[0]))
                          for i in (0, 1)] + [sum(b is None for _, b in answers[:24])]
        scores["tail_changed_from_joined"] = [
            i for i in range(24) if answers[i] != results[1][i]]
        print(seed, json.dumps(scores), flush=True)


def replay():
    raw = subprocess.check_output(["git", "archive", "--format=zip", REV, "--", *FILES])
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            archive.extractall(folder)
        shutil.copyfile(__file__, Path(folder) / "comparison.py")
        for args in (["-m", "ouroboros.meal", "--check"], ["comparison.py", "--tail"]):
            subprocess.run([sys.executable, "-B", *args], cwd=folder, check=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the archived checks")
    if sys.argv[1:] == ["--tail"]:
        compare()
    else:
        replay()
