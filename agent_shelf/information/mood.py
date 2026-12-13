"""Balanced histories preceding identical questions. No sampling or feedback."""
import sys
from itertools import product
from single import HOME, CUBE, prompt, infer

DELAYS = ("", ">>> # A new example follows.\n>>> # Read the variables below.\n")


def history(wrong, last, delay):
    return "".join(f">>> X = {y ^ wrong}\n>>> print(X)\n{y}\n"
                   for y in [1-last, last]) + DELAYS[delay]


def contexts():
    for wrong, last, delay, op in product(range(2), range(2), range(2), "BA"):
        for x in CUBE:
            yield history(wrong, last, delay) + prompt(x, "ABC", op)
    for op in "BA":
        for x in CUBE:
            yield prompt(x, "ABC", op)


if __name__ == "__main__":
    infer(list(contexts()), HOME/sys.argv[1])
