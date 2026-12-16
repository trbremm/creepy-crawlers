"""Reorder the same menu to test whether a local choice survives a wiring change."""
from direct import HERE, submit, datetime

MENU = {
    "labels": ("One space before the first number and three between numbers. line2 is a list of digit strings.",
               ["' ' + '   '.join(line2)", "'  ' + '   '.join(line2)", "' '.join(line2)"]),
    "indices": ("Iterate all valid indices of the variable-length tuple current, starting at zero.",
                ["current.index()", "range(len(current))", "range(4)"]),
    "lit": ("Return True only when every boolean in the nonempty tuple current is True, for any length.",
            ["any(current)", "current == (True, True, True, True)", "all(current)"]),
}

if __name__ == "__main__":
    folder = HERE / "drafts" / datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir()
    for name, (goal, items) in MENU.items():
        for i in range(2):
            options = items[i:] + items[:i]
            prompt = goal + "\n" + "\n".join(f"{letter}. {item}" for letter, item in zip("ABC", options))
            submit(folder, name + str(i), "Pick the correct Python expression. Output only A, B or C.", prompt, 12)
