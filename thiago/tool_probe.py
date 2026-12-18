"""Exercise Pandora selection memory on invented menus in disposable storage."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from pandora import growth
from . import ACTIONS
from .retention import Adaptive


def hint(items):
    fake = {key: None for key in ACTIONS}
    with patch.object(growth, "reply", return_value=("results", items)):
        answer, returned = growth.interact(fake, "tools")
    if returned != items:
        raise ValueError("Hint changed menu")
    if answer == "results":
        return None
    for i, key in enumerate(items, 1):
        if answer == f"results\nPreviously chosen here: {i} ({key}).":
            return key
    raise ValueError("Unrecognized hint")


def episode(root, mode):
    a, b, c, d = ACTIONS
    small = (d, c, b) if mode == "missing" else (c, a, b)
    actual = a if mode == "same" else b
    rows = []
    with patch.dict(os.environ, PANDORA_NEEDS_DB=str(root/"sandbox.db"), PANDORA_GROWTH="1"):
        adaptive = Adaptive()
        recent = None
        for items, choice in [(ACTIONS, a)]*6 + [(small, actual), (small[::-1], actual)]:
            if len(items) == 3:
                rows.append(dict(exact=hint(items), shared=recent if recent in items else None,
                                 adaptive=adaptive.predict("tool", items), actual=choice))
            fake = {key: None for key in ACTIONS}
            with patch.object(growth, "reply", return_value=("results", ())):
                growth.interact(fake, str(items.index(choice)+1), items)
            adaptive.observe("tool", choice, items)
            recent = choice
        # The child inherits only the disposable path. Reopen Pandora's actual stored counts.
        code = ("from thiago.tool_probe import hint, ACTIONS; "
                "print(hint(ACTIONS[::-1]))")
        restored = subprocess.check_output(
            [sys.executable, "-B", "-S", "-c", code], cwd=Path(__file__).resolve().parents[1],
            timeout=20, text=True).strip()
        if restored != a:
            raise ValueError("Cold restart lost supplier identity")
        return dict(firstTwo=rows, restored=restored)


def report():
    result = {}
    for mode in ("same", "changed", "missing"):
        with tempfile.TemporaryDirectory() as home:
            result[mode] = episode(Path(home), mode)
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
