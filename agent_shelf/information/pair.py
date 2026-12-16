"""Two distinct frozen local checkpoints, joined by two declared bits."""
import sys
from itertools import product
from single import HOME, CUBE, prompt, infer

sys.path.insert(0, str(HOME.parent / "routing"))
from collect import collect

PAIRS = list(product(range(2), repeat=2))
SYS = ["Return only the digit 0 or 1. " + task for task in (
    "Copy the value of A.", "Copy the value of B.",
    "Compute A XOR B. Return 1 if they differ and 0 if they are equal.")]
GRAM = 'root ::= "0" | "1"'


def scenes(split):
    for i, (a,b,c) in enumerate(CUBE):
        yield f"scene-{i}", f"A = {a}, B = {b}, C = {c}", None


def wires(split):
    for i, (a,b) in enumerate(PAIRS):
        yield f"wire-{i}", f"A = {a}, B = {b}", None


def smol_prompts():
    return ([prompt(x, order, op) for order,op in [("ACB","B"),("BCA","A")] for x in CUBE]
            + [prompt((a,b,0), "AB", "xor") for a,b in PAIRS])


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    infer(smol_prompts(), folder)
    collect(folder, ["scene"], scenes, systems=SYS, role_grammars=(GRAM,)*3)
    collect(folder, ["wire"], wires, systems=SYS[2:], role_grammars=(GRAM,))
