"""Try a new seam without resetting the learned field. Run from the repository root."""
import json
from mendel.oriented import grow
from volumes.grain import Grain
from .grain import ROOT, crossing


def fresh():
    card = json.loads((ROOT/"frankenbolt-grain/strip/genome.json").read_bytes())
    return Grain(grow(card), 903)


def play():
    animal = fresh()
    seam = 9
    print("Nine ticks. Enter a boundary 1-8 or 9 for straight. Enter repeats, q exits.")
    print("A bar means stop to listen. A dot means relief. A cross means a wrong step.")
    while True:
        try:
            choice = input("boundary> ").strip()
        except EOFError:
            break
        if choice == "q":
            break
        if choice:
            if choice not in "123456789" or len(choice) != 1:
                continue
            seam = int(choice)
        steps = crossing(animal,9,seam,-1,0,"live")
        def marks(event):
            start = event["start"]
            return "".join("." if event["delivered"] == (-1 if x < seam else 1) else "x"
                           for x in range(start, start+event["elapsed"]))
        print("|".join(marks(e) for e in steps),
              "  spans", "+".join(str(e["span"]) for e in steps))


if __name__ == "__main__":
    play()
