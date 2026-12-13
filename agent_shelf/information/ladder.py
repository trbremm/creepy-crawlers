"""Transparent context container. Every read starts from an empty cache."""
import sys
from single import HOME, CUBE, prompt, infer


def sequences():
    yield ""
    for n in range(1,8):
        for s in sorted({v*n for v in "01"} |
                        {t for v,w in ("01","10") for t in (w+v*(n-1), v*(n-1)+w)}):
            yield s


def messages(seq, x):
    return [f">>> X = {v}\n>>> print(X)\n{v}\n" for v in seq] + [prompt(x, "ABC", "B")]


def conditions():
    return [*sequences(), "reset"]


def prompts():
    return ["".join(messages("" if seq == "reset" else seq, x))
            for seq in conditions() for x in CUBE]


if __name__ == "__main__":
    infer(prompts(), HOME/sys.argv[1])
