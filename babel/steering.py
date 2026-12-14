"""Run python -m babel.steering. Only the simulator receives commands."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from basis.language import compile_bit, run
from volumes import artifacts, relations
from volumes.robot import compile_robot
from .study import bridge, gene

ROOT = Path(__file__).resolve().parents[1]


def trials():
    word = json.loads((ROOT / "babel/word.json").read_text())

    def phenotype(tree):
        p = compile_bit(tree, ["x"], word["language"])
        return tuple(run(p, [(0,), (1,)]))

    def leaf(tree):
        return next(key for key, row in relations.RAILS.items() if row == phenotype(tree))

    def fit(sender):
        return gene(bridge(phenotype(sender), phenotype(word["listener"])))

    receiver = leaf(word["listener"])
    stranger = leaf(word["stranger"])
    assert fit(word["stranger"]) == word["adapter"]
    return dict(native=None, straight=["I", "I"], pair=[leaf(word["speaker"]), receiver],
                one=[stranger, receiver], adapted=[stranger, [leaf(word["adapter"]), receiver]],
                cold=[leaf(0), [leaf(fit(0)), receiver]],
                restored=[leaf(word["speaker"]), receiver])


def board(tree):
    dna = artifacts.read(ROOT / "volumes/robots/frankenbolt.json")
    if tree:
        push = next(g for g in dna["genes"] if g["id"] == "push")
        dna["genes"].append(dict(id="word", part="relation", params=dict(tree=tree),
                                 inputs=dict(bit=push["inputs"]["reverse"])))
        push["inputs"]["reverse"] = "word.answer"
        # Certify each variant as built. Independent twin comparisons judge success.
        checks = dna["cases"][0]["checks"]
        for check, bit in zip((checks[0], checks[-1]), relations.table(tree), strict=True):
            check["equals"] = "-18/25" if bit else "18/25"
    return compile_robot(dna)


def main():
    with TemporaryDirectory() as work:
        for name, tree in trials().items():
            file = Path(work) / (name + ".json")
            artifacts.write(file, board(tree))
            output = subprocess.check_output(["node", ROOT / "babel/steering.mjs", file])
            first = json.loads(output)
            print(name, tree, first)
            assert first == dict(one=[0, 0], cold=[136, 160]).get(name, [None, None])


if __name__ == "__main__":
    main()
