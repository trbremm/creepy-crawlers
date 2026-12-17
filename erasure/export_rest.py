"""Embed the frozen readout for the meadow, including offline Node consumers."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BRAIN = HERE.parent / "docs/decide/brain.js"


def render():
    data = json.loads((HERE / "rest/readout.json").read_text(encoding="utf8"))
    if data["part"] != "compare_g4_avg_s2":
        raise ValueError("Browser uses the seed 2 comparator")
    line = "  const rest = " + json.dumps(data, allow_nan=False) + "; // erasure/export_rest.py"
    source, count = re.subn(r"^  const rest = .*; // erasure/export_rest\.py$",
                            lambda _: line, BRAIN.read_text(encoding="utf8"), flags=re.M)
    if count != 1:
        raise ValueError("Expected one readout in brain.js")
    return source


if __name__ == "__main__":
    BRAIN.write_text(render(), encoding="utf8", newline="\n")
