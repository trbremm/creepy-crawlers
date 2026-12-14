"""Hand lowering for five labels, equal sender weights, fee 1, miss 20, budget 2."""
import json

from librarian.addresses import pick
from librarian.test import load
from babel.study import SHELF
from .listen import FILE


def build():
    # Order statistics. For equal last bits the first three need one or three
    # votes. For opposite last bits their ordinary majority decides.
    before = dict(
        any3=pick("a", 1, pick("b", 1, "c")),
        all3=pick("a", pick("b", "c", 0), 0),
        mid3=["vote", "a", "b", "c"],
        mid=pick("d", pick("e", "any3", "mid3"), pick("e", "mid3", "all3")),
        some=pick("d", 1, pick("e", 1, "any3")),
        every=pick("d", pick("e", "all3", 0), 0),
        buy=pick("every", 0, "mid"),
    )
    after = dict(
        paid=["mirror", ["parity", "pulse", "reply"]],
        free=pick("pulse", "high", "low"),
        door=pick("buy", "paid", "free"),
    )
    return dict(gates={**load()["basis"], **SHELF},
                before=dict(inputs=list("abcde"), cells=before, outputs=["buy", "some", "every"]),
                after=dict(inputs=["buy", "low", "high", "reply", "pulse"], cells=after, outputs=["door"]))


if __name__ == "__main__":
    FILE.write_text(json.dumps(build(), indent=2)+"\n")
