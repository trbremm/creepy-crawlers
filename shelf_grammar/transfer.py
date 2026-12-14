"""Export the six exact register questions from transformer_shelf.channel.

Run python -m shelf_grammar.transfer from the repository root.
This tests the answer function only, with the entire world available.
"""
import json
from itertools import product
from pathlib import Path

from transformer_shelf.channel import QUESTIONS, WORLD, answers


def build():
    types = {
        "World": ["".join(map(str, world)) for world in WORLD],
        "Question": list(QUESTIONS),
        "Bit": ["0", "1"],
    }

    def first(world, question):
        return world["ABC".index(question[0])]

    def second(world, question):
        return world["ABC".index(question[1])] if len(question) == 2 else "0"

    def parity(left, right):
        return str(int(left) ^ int(right))

    def part(fn, args, note):
        return dict(id=fn.__name__, args=args, out="Bit", note=note,
                    table=[fn(*row) for row in product(*(types[a] for a in args))])

    shelf = dict(types=types, inputs={"world": "World", "question": "Question"},
                 goal="Bit", parts=[
                     part(first, ["World", "Question"], "Read the first named register."),
                     part(second, ["World", "Question"], "Read the second register or return zero."),
                     part(parity, ["Bit", "Bit"], "Return one when the two bits differ."),
                 ])
    tree = ["parity", ["first", "world", "question"], ["second", "world", "question"]]
    cases = []
    for world, bits in zip(types["World"], WORLD, strict=True):
        for question, answer in zip(QUESTIONS, answers(bits), strict=True):
            expected = str(answer)
            if parity(first(world, question), second(world, question)) != expected:
                raise ValueError((world, question, expected))
            cases.append([dict(world=world, question=question), expected])
    return shelf, cases, tree


if __name__ == "__main__":
    shelf, cases, tree = build()
    for name, data in [("third", shelf), ("third_cases", cases), ("third_tree", tree)]:
        Path(__file__).with_name(name + ".json").write_text(
            json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {len(cases)} answers against transformer_shelf.channel.answers")
