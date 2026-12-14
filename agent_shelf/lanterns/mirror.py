"""Mirror Creek, a two-beetle crossing for The Last Lantern Ferry."""
from heapq import heappop, heappush

STEPS = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}


# Frozen Qwen walker, then its single-reflection and second-beetle patches.
def walk(grid, pos, delta):
    row, col = pos
    dr, dc = delta
    new_row = row + dr
    new_col = col + dc

    if 0 <= new_row < len(grid) and 0 <= new_col < len(grid[0]) and grid[new_row][new_col] != '#':
        return (new_row, new_col)
    return pos


def mirror(delta):
    dr, dc = delta
    return (dr, -dc)


def link(delta, seams):
    for _ in range(seams):
        delta = mirror(delta)
    return delta


def twins(maps, pair, delta, seams):
    a = walk(maps[0], pair[0], delta)
    b = walk(maps[1], pair[1], link(delta, seams))
    return (a, b)


def advance(maps, pair, action, seams=1):
    delta = STEPS[action.lower()]
    ticks = 0
    while True:
        new = twins(maps, pair, delta, seams)
        if new == pair:
            break
        pair = new
        ticks += 1
        if action.islower():
            return pair, 2
    return pair, (3 + ticks if ticks else 0)


def route(maps, start, goals, fast=False, seams=1):
    """Minimize sparks then commands, or commands then sparks."""
    heap = [(0, 0, "", start)]
    seen = set()
    while heap:
        x, y, path, state = heappop(heap)
        if state in seen:
            continue
        seen.add(state)
        if state == goals:
            return path, y if fast else x
        for key in "wasdWASD":
            new, cost = advance(maps, state, key, seams)
            if new not in seen:
                dx, dy = (1, cost) if fast else (cost, 1)
                heappush(heap, (x + dx, y + dy, path + key, new))
    return None


REACHES = (
    ("A split in the reeds", (".....", ".#..."), (".#.#.", "....."),
     "A reed catches your shell. Across the stream, Pip keeps going."),
    ("The hollow jetty", ("...#..", "...##.", "......"), ("......", ".#....", ".#...."),
     "Two lines of tiny wet footprints end at the same old ferry bell."),
    ("Moonlock", ("...#...", ".#.....", ".....##", ".#....."),
     ("..#....", "...#...", ".....#.", "...##.."),
     "Two bells ring together. Out of the mist comes a walnut shell.\n"
     "  The captain is a moth in a paper hat. She has saved you both a seat."),
)
HELP = """
  Land on BOTH bells (*) together. You move the beetle on the left.
  Pip copies up and down but mirrors left and right.
  A wall (#) or the edge stops one beetle. The other keeps going.

       w           Lowercase walks one square for 2 sparks.
     a s d         UPPERCASE rolls to a stop for 3 + distance.
                   Pay for the longer of the two rolls.

  h  cheapest hint    u  undo    r  restart    ?  rules    q  quit
  No timer. Undo gives your sparks back. A bell won't hold you in place.
"""


def positions(maps):
    a, b = maps
    return ((len(a)-1, 0), (len(b)-1, len(b[0])-1)), ((0, len(a[0])-1), (0, 0))


def display(maps, pair, goals, left, turns):
    def paint(i, r):
        chars = list(maps[i][r])
        for (row, col), mark in [(goals[i], "*"), (pair[i], "@" if pair[i] == goals[i] else "o")]:
            if row == r:
                chars[col] = mark
        return " ".join(chars)
    width = 2*len(maps[0][0])-1
    print(f"\n    {'YOU':^{width}}    ~    {'PIP':^{width}}")
    for r in range(len(maps[0])):
        print(f"    {paint(0,r)}    ~    {paint(1,r)}")
    print(f"\n    {left} sparks   |   {turns} moves   |   o beetle   * bell   @ docked")


def crossing(maps, allowance):
    start, goals = positions(maps)
    state, left, past = start, allowance, []
    while True:
        display(maps, state, goals, left, len(past))
        if state == goals:
            return left
        cmd = input("  Walk wasd / roll WASD / ? > ").strip()
        if cmd.lower() in ("q", "quit"):
            return None
        if cmd.lower() in ("r", "reset"):
            state, left, past = start, allowance, []
        elif cmd.lower() in ("u", "undo"):
            if past:
                state, left = past.pop()
            else:
                print("  Already at the landing.")
        elif cmd.lower() in ("h", "hint"):
            plan = route(maps, state, goals)
            if plan is None or plan[1] > left:
                print("  This trail won't bring you home. Undo a move or restart.")
            else:
                print(f"  A firefly traces {plan[0][0]} in the air. Best route costs {plan[1]} more sparks.")
        elif len(cmd) == 1 and cmd.lower() in STEPS:
            new, cost = advance(maps, state, cmd)
            if not cost:
                print("  Both blocked. No sparks spent.")
            elif cost > left:
                print(f"  That costs {cost}. Try a cheaper move, undo or restart.")
            else:
                past.append((state, left))
                state, left = new, left-cost
                print(f"  {'Roll' if cmd.isupper() else 'Walk'}   -{cost} sparks")
                if left < 2 and state != goals:
                    print("  The jar is fading. Undo or restart to try another route.")
        else:
            print(HELP)


def main():
    print(r"""
      \ /           .     *     .           \ /
     (o.o)     M I R R O R   C R E E K     (o.o)
    ~~~~~~~   a Lantern Ferry crossing   ~~~~~~~

  The tide has split the path. Your brother Pip is on the other bank.
  You have one jar of fireflies between you and a ferry to catch.""")
    print(HELP)
    tight = input("  Press Enter for a moonlit stroll, or type * for exact budgets > ").strip() == "*"
    saved = 0
    for number, (title, a, b, story) in enumerate(REACHES, 1):
        maps = a, b
        best = route(maps, *positions(maps))[1]
        print(f"\n  {number}/3  {title}   |   best possible spend: {best}")
        spare = crossing(maps, best + (0 if tight else 4))
        if spare is None:
            return
        saved += spare
        print("\n  " + story)
    print(f"\n  Home with {saved} sparks left. The fireflies drift back into the reeds.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
