"""Does CUE's checker catch the mistakes a writer of the compiler's DNA (a body card) can make?

    python autobrain/dna/mutants.py [--cue /path/to/cue]   -> autobrain/out/dna_mutants.json

Each mutant breaks one thing in the fish or bug card. For each: does `cue vet` against autobrain/dna/schema.cue
refuse it, and what does the designer (autobrain/design.py) do with it (stops, or writes a sheet anyway)?
The last rows are well-formed but say the wrong thing: no schema can catch them (they need a round trip)."""
import argparse
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/"autobrain"))
import design as D   # noqa: E402

CARDS = {n: json.loads((ROOT/f"autobrain/bodies/{n}.body.json").read_text(encoding="utf-8")) for n in ("fish", "libbug")}


def m(card, why, f, wellformed=False):
    return dict(card=card, why=why, f=f, wellformed=wellformed)


MUTANTS = [
    m("libbug", "a pair of eyes given 3 entries", lambda c: c["senses"]["eyes"].update(size=3)),
    m("fish", "the need is sensed by a sense the body lacks", lambda c: c["needs"][0].update(sensed_by="nose")),
    m("libbug", "a walker with no legs per segment", lambda c: c["body"].pop("legs_per_segment")),
    m("libbug", "12 legs written as 10 leg actions", lambda c: c["actions"]["legs"].update(size=10)),
    m("fish", "an undulating body without its wave amplitude", lambda c: c["numbers"].pop("wave_amp")),
    m("fish", "arousal while sensed, but no vigour levels", lambda c: c["numbers"].pop("vigour")),
    m("fish", "a range written backwards", lambda c: c["senses"]["eye"].update(range=[1, 0])),
    m("fish", "an odd beat (a ring can only beat with an even period)", lambda c: c["numbers"].update(beat_ticks=15)),
    m("fish", "no needs at all", lambda c: c.update(needs=[])),
    m("fish", "a port with no sign", lambda c: c["actions"]["bends"].update(sign="")),
    m("fish", "a port code outside the vocabulary ('eye')", lambda c: c["senses"]["eye"].update(code="eye")),
    m("fish", "a gait the compiler does not know ('swim')", lambda c: c["body"].update(locomotion="swim")),
    m("fish", "cruise vigour above full", lambda c: c["numbers"]["vigour"].update(cruise=1.2)),
    # well-formed but wrong in meaning: a schema cannot see these
    m("fish", "flees food instead of approaching it", lambda c: c["needs"][0].update(approach=False), True),
    m("fish", "beat twice as slow (32 ticks)", lambda c: c["numbers"].update(beat_ticks=32), True),
    m("libbug", "eyes and legs swapped left for right in the sign text", lambda c: c["senses"]["eyes"].update(
        sign="brightness of food in the right and the left eye"), True),
]


def vet(cue, card):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(card, f)
    r = subprocess.run([cue, "vet", "-d", "#Body", str(HERE/"schema.cue"), f.name], capture_output=True, text=True)
    Path(f.name).unlink()
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[:2]


def designer(card):
    try:
        sheet = D.derive_sheet(card, D.Trace())
        e, lines = D.L.check_sheet(sheet)
        return f"wrote {len(lines)} want lines"
    except Exception as err:      # noqa: BLE001 - we report how it fails
        return f"stopped: {type(err).__name__} {err}"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--cue", default="cue")
    a = a.parse_args()
    D.L.FUNCTIONS.update(D.EXTRA_FUNCTIONS)
    rows = []
    for name, card in CARDS.items():
        ok, msg = vet(a.cue, card)
        rows.append(dict(card=name, why="unchanged card", vet_pass=ok, vet_says=msg, designer=designer(card), wellformed=True))
    for mu in MUTANTS:
        c = copy.deepcopy(CARDS[mu["card"]])
        mu["f"](c)
        ok, msg = vet(a.cue, c)
        rows.append(dict(card=mu["card"], why=mu["why"], vet_pass=ok, vet_says=msg, designer=designer(c),
                         wellformed=mu["wellformed"]))
    for r in rows:
        print(f"{'PASS' if r['vet_pass'] else 'REFUSED':8} {r['card']:7} {r['why'][:52]:52} designer: {r['designer'][:60]}")
        if not r["vet_pass"]:
            print(f"{'':17}cue: {r['vet_says'][0][:110]}")
    bad = [r for r in rows if not r["wellformed"]]
    print(f"\nmalformed mutants refused by cue vet: {sum(not r['vet_pass'] for r in bad)} of {len(bad)}; "
          f"well-formed (unchanged + wrong meaning) passed: {sum(r['vet_pass'] for r in rows if r['wellformed'])} of "
          f"{sum(r['wellformed'] for r in rows)}")
    (ROOT/"autobrain/out/dna_mutants.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
