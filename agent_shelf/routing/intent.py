"""Compare language intent, learned word cues and fixed arithmetic on new questions."""
import sys
import re
import numpy as np
from collect import HOME, PREFIX, ROLES, cases, collect
from director import SEEDS, features, train, words

LABELS = ("ADD", "GAP", "MAX")
MENU = ("ADD for the sum", "GAP for the absolute difference", "MAX for the larger number")
GRAMMAR = 'root ::= "ADD" | "GAP" | "MAX"'
SCENES = [
    ("Two baskets weigh 8 and 19 kilograms.",
     "What is their total weight?", "What is the difference in weight?", "What is the larger weight?"),
    ("Red collected 27 tokens and Blue collected 11 tokens.",
     "How many did they collect together?", "How many did the winner lead by?", "How many did the winner collect?"),
    ("A gecko moved 16 steps on Monday and 29 steps on Tuesday.",
     "How many steps across both days?", "How many extra steps on the more active day compared with the other?",
     "How many steps on the more active day?"),
    ("The readings are 41 and 18.",
     "Add the readings.", "How far apart are the readings?", "Which reading is greater?"),
]
# Independent answer key. Neither operand extraction nor dispatch sees it.
TARGETS = [(27,11,19), (38,16,27), (45,13,29), (59,23,41)]


def brief(options):
    return "Choose the requested operation. Return only its label. " + "; ".join(options) + ". Do not calculate."


SYSTEMS = [brief(MENU), brief(MENU[::-1]), PREFIX+ROLES[2], PREFIX+ROLES[3]]


def questions(split):
    for i, scene in enumerate(SCENES):
        for j in range(3):
            yield f"intent-{i}-{j}", scene[0]+" "+scene[j+1], TARGETS[i][j]


def freeze(folder):
    folder.mkdir(exist_ok=True)
    path = folder/"dispatch.npz"
    if path.exists():
        return
    rows = list(cases("train"))
    qs = [q for _,q,_ in rows]
    vocab = sorted(set.union(*map(words, qs)))
    data = {"vocab": vocab}
    labels = np.eye(3)[[int(k.split("-")[-1]) for k,_,_ in rows]]
    for seed in SEEDS:
        for name,x,y in [("text",features(qs,vocab),labels), ("wire",np.eye(3),np.eye(3))]:
            for i, array in enumerate(train(x,y,seed)):
                data[f"{name}_{seed}_{i}"] = array
    with path.open("xb") as f:
        np.savez(f, **data)


def calc(op, a, b):
    if op == "ADD":
        return a+b
    if op == "GAP":
        return abs(a-b)
    if op == "MAX":
        return max(a,b)
    return None


def operands(question):
    a,b = map(int,re.findall("[0-9]+",question))
    return a,b


def verify():
    for a in range(51):
        for b in range(51):
            lo,hi = sorted((a,b))
            assert [calc(op,a,b) for op in LABELS] == [sum((a,b)),hi-lo,hi]
    for key,q,t in questions(None):
        outputs = [calc(op,*operands(q)) for op in LABELS]
        assert len(set(outputs)) == 3 and outputs[int(key[-1])] == t


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    verify()
    freeze(folder)
    collect(folder, ["intent"], questions, systems=SYSTEMS,
            role_grammars=(GRAMMAR, GRAMMAR, None, None))
