"""How many standard wrong builds does each sheet's clash suite kill on the hand two-cords fish board?

    python autobrain/mutants.py            # writes autobrain/out/fish.mutants.json

A want that already fails on the correct board cannot count as a kill, so kills are counted only over wants
that pass on the unmutated board (the generated sheet's carry_steer band fails it; see the report)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from volumes.lower import lower_twowant   # noqa: E402
from volumes import clash                 # noqa: E402

hand = json.loads((ROOT/"volumes/ladder/twowant2.sheet.json").read_text(encoding="utf-8"))
gen = json.loads((ROOT/"autobrain/out/fish.sheet.json").read_text(encoding="utf-8"))
board, _ = lower_twowant(hand, json.loads((ROOT/"volumes/ladder/twowant2_two_cords.plan.json").read_text(encoding="utf-8")))
out = {}
for tag, sheet in (("hand", hand), ("generated", gen)):
    base = {r["want"] for r in clash.clashes(sheet, board) if r["status"] == "fail"}
    rows = clash.mutation_report(sheet, board)
    killed = {m: sorted(set(w) - base) for m, w in rows.items() if isinstance(w, list)}
    out[tag] = dict(base_fail=sorted(base), mutants=len(rows), refused=sum(isinstance(w, str) for w in rows.values()),
                    killed=sum(bool(w) for w in killed.values()),
                    survivors=sorted(m for m, w in killed.items() if not w), by_mutant=killed)
    print(tag, {k: v for k, v in out[tag].items() if k not in ("by_mutant", "survivors")}, flush=True)
(ROOT/"autobrain/out/fish.mutants.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
