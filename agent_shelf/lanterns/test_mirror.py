"""Verify the assembled crossing with an independent finite graph."""
import io
from itertools import product
from contextlib import redirect_stdout
from unittest import TestCase, main
from unittest.mock import patch
import mirror as game


def floor(grid):
    return {(r, c) for r, line in enumerate(grid) for c, tile in enumerate(line) if tile == "."}


def reference(floors, pair, cmd, count):
    dr, dc = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}[cmd.lower()]
    def endpoint(grid, position, sign):
        r, c = position
        n = 0
        while (r+dr, c+sign*dc) in grid:
            r, c = r+dr, c+sign*dc
            n += 1
            if cmd.islower():
                break
        return (r, c), n
    a, na = endpoint(floors[0], pair[0], 1)
    b, nb = endpoint(floors[1], pair[1], (-1)**count)
    n = max(na, nb)
    return (a, b), (0 if not n else (2 if cmd.islower() else 3+n))


def optimum(graph, start, end, fast):
    # Relax all edges to a fixed point, independent of the game's priority queue.
    dist = {start: (0, 0)}
    changed = True
    while changed:
        changed = False
        for state, edges in graph.items():
            if state not in dist:
                continue
            for dest, cost in edges:
                x, y = dist[state]
                candidate = (x+1, y+cost) if fast else (x+cost, y+1)
                if dest not in dist or candidate < dist[dest]:
                    dist[dest] = candidate
                    changed = True
    return dist.get(end)


class Crossing(TestCase):
    def test_graph(self):
        for title, a, b, _ in game.REACHES:
            maps = a, b
            floors = floor(a), floor(b)
            start, end = game.positions(maps)
            graph = {}
            for pair in product(*floors):
                graph[pair] = []
                for cmd in "wasdWASD":
                    for n in (0, 1, 2):
                        actual = game.advance(maps, pair, cmd, n)
                        self.assertEqual(actual, reference(floors, pair, cmd, n))
                        dest, cost = actual
                        reverse = cmd.translate(str.maketrans("adAD", "daDA")) if n == 1 else cmd
                        self.assertEqual(game.advance(maps[::-1], pair[::-1], reverse, n),
                                         (dest[::-1], cost))
                        if n == 1:
                            graph[pair].append(actual)
            for fast in (True, False):
                path, cost = game.route(maps, start, end, fast)
                order = (len(path), cost) if fast else (cost, len(path))
                self.assertEqual(order, optimum(graph, start, end, fast))
                state, spent = start, 0
                for key in path:
                    state, price = reference(floors, state, key, 1)
                    spent += price
                self.assertEqual((state, spent), (end, cost))
            self.assertLess(cost, game.route(maps, start, end, True)[1])
            self.assertGreater(len(path), len(game.route(maps, start, end, True)[0]))
            print(title, len(graph), "states", "min spend", (path, cost),
                  "min moves", game.route(maps, start, end, True),
                  "straight", game.route(maps, start, end, seams=0))
        self.assertIsNone(game.route(maps, start, end, seams=0))
        straight = {pair: [reference(floors, pair, cmd, 0) for cmd in "wasdWASD"]
                    for pair in graph}
        self.assertIsNone(optimum(straight, start, end, False))

    def test_block_required(self):
        # At stage 1 A is behind a reed while Pip can walk left.
        _, a, b, _ = game.REACHES[0]
        start, goals = game.positions((a, b))
        seen, pending = {start}, [start]
        while pending:
            pair = pending.pop()
            for cmd in "wasd":
                new, _ = game.advance((a, b), pair, cmd)
                if new not in seen and all(x != y for x, y in zip(pair, new)):
                    seen.add(new)
                    pending.append(new)
        self.assertNotIn(goals, seen)

    def test_break_even(self):
        for n in range(1, 7):
            grids = (("."*(n+1),),)*2
            start, goals = game.positions(grids)
            self.assertEqual(game.advance(grids, start, "D"), (goals, 3+n))
            self.assertEqual(game.route(grids, start, goals)[1], min(2*n, 3+n))

    def test_play(self):
        for difficulty in ("*", ""):
            stream = [difficulty, "?", "s", "h", "d", "u", "r", *"dwDwDwwddWdsdsDww"]
            out = io.StringIO()
            with patch("builtins.input", side_effect=stream), redirect_stdout(out):
                game.main()
            self.assertIn("Home with " + ("0" if difficulty else "12"), out.getvalue())


if __name__ == "__main__":
    main()
