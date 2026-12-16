"""Extract two counts with local Qwen, then render with a fixed join."""
from itertools import permutations, product
import sys
from direct import HERE, submit, datetime
from ferry import draw


def check(folder, live):
    words = ["zero", "one", "two", "three"]
    passed = 0
    for lead, gap in permutations(range(1, 4), 2):
        name = f"counts-{lead}-{gap}"
        goal = (f"{words[lead].title()} space{'s' if lead > 1 else ''} before the first number "
                f"and {words[gap]} between numbers. line2 is a list of digit strings.")
        if live:
            reply = submit(folder, name, "Return only two integers separated by a single space. "
                           "First the number of leading spaces, then the number of spaces between numbers.",
                           goal, 12)
        else:
            reply = (folder / (name + ".txt")).read_text(encoding="utf-8")
        passed += reply == f"{lead} {gap}"
        print(name, repr(reply))
        if (lead, gap) == (1, 3) and reply == "1 3":
            a, b = map(int, reply.split())
            hits = 0
            for n in range(4, 10):
                labels = " " * a + (" " * b).join(map(str, range(1, n + 1)))
                hits += sum(draw(board).splitlines()[1] == labels
                            for board in product((False, True), repeat=n))
            print("Ferry label matches", hits, "/ 1008")
    print("Exact pairs", passed, "/ 6")


if __name__ == "__main__":
    live = len(sys.argv) == 1
    folder = HERE / "drafts" / (datetime.now().strftime("%Y%m%d-%H%M%S") if live else sys.argv[1])
    if live:
        folder.mkdir()
    print(folder)
    check(folder, live)
