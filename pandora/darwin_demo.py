"""Try a frozen Darwin in a new process. Switch numbers start at one."""
import argparse
import json

from mendel import darwin, scholar
from .darwin_school import ROOT, SEEDS, digest, panel, run, assess


def bench(seed=11, target="A", control="live"):
    saved = json.loads((ROOT / f"council/darwin/{seed}.json").read_bytes())
    board = darwin.grow(darwin.write(seed))
    if digest(board) != saved["board"] or board["gene"] != saved["genome"]:
        raise ValueError("Wrong pupil")
    # Keep one environment and the same parental seam for these comparisons.
    world = panel(60001, 1, True)[0]
    trials = []
    for code in (6, 7, 0, 2, 4):
        for mirror in (False, True):
            parents = [code ^ 4, code ^ 3, 2]
            trials.append(dict(world, parents=parents, mirror=mirror, target="AC".index(target),
                               body=darwin.specimen(*parents, mirror)))
    cut = {} if control == "live" else {control: True}
    result, = run(board, [dict(trials=trials, saved=saved["checkpoint"], cut=cut)])
    print(f"Darwin {seed} | restore {target}, protect {'C' if target=='A' else 'A'} | {control}")
    print("bits mount   start test spare back proposal end  verdict")
    for w, row in zip(trials, result["rows"], strict=True):
        before, first, seen, back, edit, after, ok = row
        bits = format(scholar.inherit(*w["parents"]), "03b")[::-1]
        mount = "mirror" if w["mirror"] else "normal"
        test = str(first+1) if first < 3 else "-"
        name = {None:"-", 0:"..", 1:"A.", 2:".C", 3:"AC"}
        proposal = f"flip {edit}" if edit else "stop"
        harm = assess(w, edit)[1]
        verdict = "protected end changed" if harm else "pass" if ok else "miss"
        print(f"{bits}  {mount}  {name[before]:5} {test:4} {name[seen]:5} {name[back]:4} "
              f"{proposal:8} {name[after]:4} {verdict}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS, default=11)
    parser.add_argument("--target", choices="AC", default="A")
    parser.add_argument("--control", choices=["live", "reverse", "skip", "deaf", "erase"], default="live")
    bench(**vars(parser.parse_args()))
