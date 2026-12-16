"""Build, replay or play with the frozen active reader. Requires NumPy."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

import numpy as np

from . import rotate_recall as field
from .genome_reader import Reader, develop


ROOT = Path(__file__).parent / "results"
FROZEN = ROOT / "genome_reader.json"
SOURCES = [*field.SOURCES[:2], (2, 2, 2)]


def scene(word, gain=10000, decoy=SOURCES[2]):
    return field.simulate([*SOURCES[:2], decoy],
                          np.eye(4)[list(word)] * np.array([[1], [1], [gain]]))


def solo(i, phase=0):
    return field.simulate([SOURCES[i]], [np.eye(4)[phase]])


def write(path, record):
    with path.open("x", encoding="utf-8") as out:
        json.dump(record, out, indent=2, allow_nan=False)
        out.write("\n")


def check(record):
    active, cut = Reader(record), Reader(record, cut=True)
    cues = [solo(0), solo(1)]
    # Independent expected sites for the original calibration fixture.
    pairs = [((2,0,-2), (-2,0,2)), ((0,2,-2), (0,-2,2))]
    targets = [[field.read(solo(i, k), *pairs[i]) for k in range(4)] for i in range(2)]
    flat = next(t for t in record["trials"] if t["gene"] ==
                dict(record["winner"]["gene"], slope=0))
    flat_ref = complex(*flat["reference"])
    flat_pairs = [tuple(map(tuple, p)) for p in flat["pairs"]]
    counts = Counter()
    errors = dict(solo=0., fixed=0., swapped=0., direct=0.)
    rows = []
    for n, word in enumerate(product(range(4), repeat=3)):
        data = scene(word)
        displaced = scene(word, decoy=(2, 2, 1))
        fixed = []
        # Reverse order each time, so successive requests can repeat.
        for i in (0, 1) if n % 2 == 0 else (1, 0):
            cue = cues[i]
            chosen, z, answer = active.ask(cue, data)
            counts["pose"] += chosen == pairs[i]
            counts["active"] += answer == word[i]
            counts["silent"] += answer is None
            errors["solo"] = max(errors["solo"], abs(z-targets[i][word[i]]))
            errors["direct"] = max(errors["direct"], abs(z-field.read(data, *chosen)))
            _, locked, a = active.ask(cue, data, intervention=lambda _: pairs[0])
            fixed.append(locked)
            counts["fixed"] += a == word[i]
            _, swapped, b = active.ask(cue, data, intervention=lambda _: pairs[1-i])
            counts["swap_other"] += b == word[1-i]
            errors["swapped"] = max(errors["swapped"], abs(swapped-targets[1-i][word[1-i]]))
            _, _, rev = active.ask(cue, data, intervention=lambda p: p[::-1])
            counts["reversed_plus_two"] += rev == (word[i]+2) % 4
            _, _, single = active.ask(cue, data, intervention=lambda p: (p[0], None))
            counts["single"] += single == word[i]
            _, plane, _ = active.ask(cue, data, intervention=lambda _: flat_pairs[i])
            counts["flat"] += field.decode(plane, flat_ref) == word[i]
            counts["cut_silent"] += cut.ask(cue, data)[2] is None
            counts["displaced"] += active.ask(cue, displaced)[2] == word[i]
            rows.append(dict(word=word, cue=i, answer=answer, raw=[z.real, z.imag],
                             fixed=a, swapped=b, reversed=rev, single=single))
        errors["fixed"] = max(errors["fixed"], abs(fixed[0]-fixed[1]))
    blank = np.zeros_like(cues[0])
    for cue in [blank, cues[0]+cues[1]]:
        assert active.ask(cue, data) == (None, 0j, None)
    for i, cue in enumerate(cues):
        assert active.ask(cue, solo(1-i))[2] is None
    assert counts["pose"] == counts["active"] == counts["cut_silent"] == 128
    assert counts["fixed"] == 80 and counts["swap_other"] == counts["reversed_plus_two"] == 128
    assert max(errors.values()) < 1e-12
    return dict(requests=128, counts=dict(counts), max_error=errors,
                blank_or_tied_cue_silent=2, missing_target_silent=2, rows=rows)


def reflect(record):
    """Regrow on mirrored solos before constructing any test mixtures."""
    mirror = (2, 2, -2)
    cues = [solo(0), solo(1)]
    new = develop([*cues, field.simulate([mirror], [np.eye(4)[0]])])
    assert new["winner"]["gene"] == dict(record["winner"]["gene"], slope=1)
    readers = {"original": Reader(record), "regrown": Reader(new)}
    scores = {name: Counter() for name in readers}
    totals = Counter()
    worst = 0.
    for word in product(range(4), repeat=3):
        waves = scene(word, decoy=mirror)
        for i, kind in zip((0, 1, 1, 0), ("first", "switch", "repeat", "switch")):
            totals[kind] += 1
            for name, reader in readers.items():
                pair, z, value = reader.ask(cues[i], waves)
                scores[name][kind] += value == word[i]
                if name == "regrown":
                    tip = ((2,0,2), (0,2,2))[i]
                    assert pair == (tip, field.flip(tip))
                    v = field.trace(waves, *pair)
                    worst = max(worst, abs(z-complex(v[0]-v[2], v[1]-v[3])))
    assert scores["regrown"] == totals and worst < 1e-12
    # Examine the original flat mount's phase boundary from isolated flashes.
    flat = next(t for t in record["trials"] if t["gene"] ==
                dict(record["winner"]["gene"], slope=0))
    nuisance = field.read(solo(2), *flat["pairs"][0])
    ratio = 10000*nuisance / complex(*flat["reference"])
    angle = float(np.angle(ratio, deg=True))
    boundary = abs(angle % 90 - 45)
    return dict(reflected=new, totals=totals, correct=scores, max_error=worst,
                flat_angle=angle, degrees_to_boundary=boundary,
                flat_target_deflection_bound=float(np.degrees(np.arcsin(1/abs(ratio)))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, help="Develop from solos into a new JSON file")
    parser.add_argument("--reader", type=Path, default=FROZEN)
    parser.add_argument("--save", type=Path, help="Save checks to a new file")
    parser.add_argument("--reflect", action="store_true", help="Compare original and regrown mounts")
    parser.add_argument("--word", type=int, nargs=3, choices=range(4), metavar=("X","Y","D"))
    parser.add_argument("--cues", default="xyyx")
    parser.add_argument("--gain", type=float, default=10000)
    parser.add_argument("--shift", action="store_true", help="Move distractor down one site")
    parser.add_argument("--mirror", action="store_true", help="Build or play with distractor at z=-2")
    args = parser.parse_args()
    if sum((bool(args.build), bool(args.word), args.reflect)) > 1:
        parser.error("Choose one of --build, --word or --reflect")
    if args.mirror and not (args.build or args.word):
        parser.error("Use --mirror with --build or --word")
    if args.shift and (args.mirror or not args.word):
        parser.error("Use --shift with --word on the original scene")
    decoy = (2, 2, -2 if args.mirror else 1 if args.shift else 2)
    if args.build:
        record = develop([solo(0), solo(1), field.simulate([decoy], [np.eye(4)[0]])])
        write(args.build, record)
        print(record["winner"])
        return
    record = json.loads(args.reader.read_text(encoding="utf-8"))
    if args.word:
        if not args.cues or set(args.cues) - set("xy"):
            parser.error("Use a sequence of x and y cues")
        reader = Reader(record)
        data = scene(args.word, args.gain, decoy)
        for c in args.cues:
            p, z, answer = reader.ask(solo("xy".index(c)), data)
            print(c, p, f"{z:.6g}", "->", answer)
        return
    if not __debug__:
        parser.error("Run checks without -O so assertions are enabled")
    report = reflect(record) if args.reflect else check(record)
    print({k:v for k,v in report.items() if k not in ("rows", "reflected")})
    if args.save:
        write(args.save, report)


if __name__ == "__main__":
    main()
