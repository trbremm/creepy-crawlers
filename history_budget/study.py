"""Run python -S -m history_budget.study. Inputs are binary unless missing (-1)."""
from collections import defaultdict, deque
from itertools import combinations, product
import json
from pathlib import Path

from .read import load
from label_feedback.memory import GENE, grow
from volumes.memory_classes import distinguish, refine

START, TURN, COST, SLOT = grow(json.loads(GENE.read_text()))
CASES = tuple(product(range(2), repeat=2))  # sender at seed one, true door
EVENTS = tuple(product(range(2), repeat=3))  # plus disclose miss next
EMPTY = "00000"


def encounter(state, signal, sender, door):
    events = []

    def transmit(x):
        events.append(x)
        return sender if x else 1

    nxt, purchase, action, history = TURN(
        state, None if signal == -1 else signal,
        lambda: transmit(1), lambda: transmit(door), 0)
    assert events == [1]*purchase + [door]
    return nxt, (purchase, action), "".join(map(str, history))


def control():
    def prime(word, last):
        state, signal = START, -1
        for bit in word:
            state, (_, a), _ = encounter(state, signal, 1, int(bit))
            signal = a ^ int(bit)
        state, (_, a), h = encounter(state, signal, 0, last)
        assert h == word and a == last
        return state

    left = prime("00011", 1)
    right = prime("10001", 1)
    cut = prime("00011", 0)
    result = []
    for s in (left, right, cut):
        assert encounter(s, -1, 1, 0)[1] == (0, 0)
        result.append(encounter(s, 0, 1, 0)[1:])
    assert [r[0][0] for r in result] == [1, 0, 0]
    return result


def explore():
    # Key by actual compiled queues. The extra signal is a promise from the environment.
    paths = {(START, -1): ()}
    queue = deque(paths)
    histories = {START: EMPTY}
    moves, expected, post = {}, {}, {}
    while queue:
        s, f = queue.popleft()
        history = histories[s]
        updated = history if f == -1 else history[1:] + str(int(s[SLOT][0]) ^ f)
        expected[s, f] = updated
        for sender, door in CASES:
            dest, out, read = encounter(s, f, sender, door)
            assert read == updated
            assert histories.setdefault(dest, read) == read
            assert int(dest[SLOT][0]) == out[1]
            # Once feedback has been incorporated, all routes into read agree.
            assert moves.setdefault((read, sender, door), (out, dest)) == (out, dest)
            for report in (0, 1):
                g = out[1] ^ door if report else -1
                target = read[1:] + str(door) if report else read
                event = sender, door, report
                arc = (out, target)
                assert post.setdefault(read, {}).setdefault(event, arc) == arc
                if (dest, g) not in paths:
                    paths[dest, g] = paths[s, f] + (event,)
                    queue.append((dest, g))
    assert all(tuple(arcs) == EVENTS for arcs in post.values())
    return histories, expected, post, moves, paths


def study():
    controls = control()
    histories, updates, post, moves, paths = explore()
    labels = {s: h+str(int(s[SLOT][0])) for s, h in histories.items()}
    assert len(set(labels.values())) == len(labels)
    classes = refine(post)
    groups = defaultdict(list)
    for h, k in classes.items():
        groups[k].append(h)
    # Try keeping the future class of history and one bit for the last action.
    colors = {s: (classes[h], int(s[SLOT][0])) for s, h in histories.items()}
    codes = defaultdict(dict)
    for (s, f), h in updates.items():
        codes[s][f] = classes[h]
    assert all(-1 in t and 0 in t for t in codes.values())
    # Each non-mergeable pair of classes must have a common legal separation.
    reps = {}
    for s, c in colors.items():
        if c not in reps or len(codes[s]) > len(codes[reps[c]]):
            reps[c] = s
    longest = 0
    for a, b in combinations(reps.values(), 2):
        paths_ab = [distinguish(post, updates[a, f], updates[b, f])
                    for f in codes[a].keys() & codes[b].keys() if codes[a][f] != codes[b][f]]
        assert paths_ab and all(paths_ab)
        longest = max(longest, min(map(len, paths_ab)))
    # Check that every common legal event at a merged record has one successor.
    decode, purchase, response = {}, {}, {}
    for (s, f), h in updates.items():
        assert decode.setdefault((colors[s], f), classes[h]) == classes[h]
        for sender, door in CASES:
            (buy, action), dest = moves[h, sender, door]
            assert purchase.setdefault(classes[h], buy) == buy
            key = classes[h], sender if buy else None, sender if door else 1
            reply = action, colors[dest]
            assert response.setdefault(key, reply) == reply
    assert (len(histories), len(paths), len(reps), longest) == (62, 156, 46, 4)
    assert (len(post), len(groups)) == (32, 24)
    assert all(len(words) == 1 or (len(words) == 2 and
               words[0][1:] == words[1][1:] and words[0][1:].count("1") in (1, 3))
               for words in groups.values())
    root, turn = load()
    assert root == colors[START]
    for (s, f), h in updates.items():
        for sender, door in CASES:
            (buy, action), dest = moves[h, sender, door]
            events = []
            result = turn(colors[s], None if f == -1 else f,
                          lambda: events.append("ask") or sender,
                          lambda: events.append("pulse") or (sender if door else 1))
            assert events == ["ask"]*buy + ["pulse"]
            assert result == (colors[dest], buy, action)
    return dict(control=controls, steps=COST, queues=len(START),
                reachable=len(histories), feedback_pairs=len(paths),
                before=len(reps), longest=longest,
                after_records=len(post), after=len(groups),
                groups=list(groups.values()), start=colors[START],
                update=[[list(c), f, j] for (c, f), j in decode.items()],
                buy=[purchase[k] for k in range(len(groups))],
                act=[[j, r, p, a, dest] for (j, r, p), (a, dest) in response.items()])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = study()
    frozen = Path(__file__).with_name("table.json")
    assert json.loads(frozen.read_text()) == json.loads(json.dumps(result))
    print({k: v for k, v in result.items() if k not in ("groups", "update", "buy", "act")})
