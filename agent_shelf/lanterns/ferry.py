"""The Last Lantern Ferry. Python 3, no downloads or model required."""
from collections import deque
import random


TITLE = r"""
                 .          *          )
         *             \ /       .
              o       (o.o)       o
              |    ___/ : \___    |
           ___|___/___________\___|___
           \_________________________/
        ~~~     ~~~~       ~~~~     ~~~

            T H E   L A S T   L A N T E R N
                       F E R R Y
"""

STOPS = (
    ("Reed Quay", "....*",
     "A moth waits under a wet leaf, holding a ticket twice her size.",
     "The moth folds her ticket into a little hat and climbs aboard."),
    ("The Sunken Willow", "***.*..",
     "Three crickets are trying to keep a cello out of the water.",
     "The cello comes aboard first. The crickets follow in single file."),
    ("Thimble Island", ".*...***",
     "Your little brother stands on the jetty in his best rubber boots.",
     "He leaps aboard. 'I saved you a seat,' he says. On your own boat."),
)
HELP = """
  Light every lantern (*) to bring the ferry in. A dot (.) means dark.
  Tap a number to flip that lantern AND its two neighbours.
  The row is a ring. The first and last lanterns touch.

  h  hint      u  undo      r  restart pier      ?  rules      q  quit
"""


# Three local Qwen parts. See drafts/ for the originals and repair notes.
def strike(board, i):
    new_board = list(board)
    left = (i - 1) % len(board)
    right = (i + 1) % len(board)
    new_board[i] = not new_board[i]
    new_board[left] = not new_board[left]
    new_board[right] = not new_board[right]
    return tuple(new_board)


def draw(board):
    line1 = []
    for lit in board:
        if lit:
            line1.append("(*)")
        else:
            line1.append("(.)")
    line1 = "-".join(line1)
    line2 = " " + "   ".join(str(i + 1) for i in range(len(board)))
    return f"{line1}\n{line2}"


def solve(board):
    queue = deque([(board, [])])
    visited = {board}
    while queue:
        current, path = queue.popleft()
        if all(current):
            return path
        for i in range(len(current)):
            new_board = strike(current, i)
            if new_board not in visited:
                visited.add(new_board)
                queue.append((new_board, path + [i]))
    return None


def chart(board, taps, best):
    row, numbers = draw(board).splitlines()
    print(f"\n    /{'-' * len(row)}\\       {sum(board)}/{len(board)} lit")
    print(f"    {row}        {taps} taps")
    print(f"    {numbers}        Shortest crossing: {best}")


def pier(start):
    board = start
    best = len(solve(board))
    past = []
    while not all(board):
        chart(board, len(past), best)
        cmd = input("\n  Tap 1-%d  [h/u/r/?/q] > " % len(board)).strip().lower()
        if cmd in ("q", "quit", "exit"):
            return None
        if cmd in ("h", "hint"):
            path = solve(board)
            print(f"  A glowworm lands on {path[0] + 1}. You can finish in {len(path)} taps.")
        elif cmd in ("u", "undo"):
            if past:
                board = past.pop()
            else:
                print("  No taps to undo yet.")
        elif cmd in ("r", "reset", "restart"):
            past.clear()
            board = start
        elif cmd in ("?", "help"):
            print(HELP)
        elif cmd in {str(i + 1) for i in range(len(board))}:
            past.append(board)
            board = strike(board, int(cmd) - 1)
        else:
            print("  Choose a lantern number, or type ? for the rules.")
    chart(board, len(past), best)
    if len(past) == best:
        print("\n  A perfect crossing. The bell rings once.")
    return len(past), best


def main():
    print(TITLE)
    print("  You're a beetle at the helm of a walnut shell. Fog has swallowed")
    print("  the river. Three piers still have passengers waiting to go home.")
    print(HELP)
    total = shortest = 0
    for i, (name, pattern, arrival, departure) in enumerate(STOPS, 1):
        print(f"\n  ~~~ {i} / 3    {name} ~~~\n  {arrival}")
        result = pier(tuple(c == "*" for c in pattern))
        if result is None:
            return
        total += result[0]
        shortest += result[1]
        print("  " + departure)
    print("\n  By dawn the fog lifts. Your brother is asleep inside the cello.")
    print("  The moth has made you a hat. Everyone is home.")
    print(f"\n  Three crossings in {total} taps. Shortest route: {shortest}.")
    while input("\n  Sail to a mystery pier? [y/N] ").strip().lower() in ("y", "yes"):
        size = random.choice((5, 7, 8))
        board = (True,) * size
        for i in random.sample(range(size), random.randint(2, size - 1)):
            board = strike(board, i)
        print("\n  ~~~ The midnight crossing ~~~")
        if pier(board) is None:
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
    print("  ~~~ Goodnight, captain. ~~~")
