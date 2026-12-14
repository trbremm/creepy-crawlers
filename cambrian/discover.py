"""Learn a finite receiver from resettable terminal observations."""
from dataclasses import dataclass
from itertools import product

from volumes.genome import node, link
from language_shelf.clause import F
from .boards import Board
from .inquiry import Scientist

LETTERS = "ABCD"


def words(n):
    return map("".join, product(LETTERS, repeat=n))


@dataclass(frozen=True)
class Memory:
    examples: tuple
    transitions: tuple
    answers: tuple

    def state(self, word):
        s = 0
        for c in word:
            s = self.transitions[s][LETTERS.index(c)]
        return s

    def __call__(self, word):
        return self.answers[self.state(word)]

    def compile(self):
        """One delayed state number. Read the updated answer on the same tick."""
        nodes = {}

        def emit(op, *args):
            name = "n"+str(len(nodes))
            nodes[name] = node(op,*args)
            return name+".out"

        def lookup(index, values):
            result = values[0]
            for i, value in enumerate(values[1:], 1):
                unequal = emit("nonzero", emit("add", index, {"value":-i}))
                result = emit("select", unequal, result, value)
            return result

        rows = []
        for targets in self.transitions:
            t = {"value":targets[-1]}
            for c, dest in zip(LETTERS[:-1], targets):
                t = emit("select","@"+c, {"value":dest}, t)
            rows.append(t)
        nxt = lookup(link("state"), rows)
        nodes["state"] = node("add", nxt, {"value":0})
        out = lookup("state.out", [{"value":v} for v in self.answers])
        nodes["answer"] = node("add", out, {"value":0})
        return Board(dict.fromkeys(LETTERS[:-1], F), nodes,
                     state="state.out", answer="answer.out")


def learn(probe, depth=1, *, lessons=()):
    """Bounded-world observation table. No equivalence oracle. May not halt on infinite-state tasks."""
    data = {}

    def ask(word):
        if word not in data:
            data[word] = int(probe(word))
        return data[word]

    access = [w for n in range(depth+1) for w in words(n)]
    for lesson in lessons:
        if any(c not in LETTERS for c in lesson):
            raise ValueError(lesson)
        for i in range(depth+1, len(lesson)+1):
            if lesson[:i] not in access:
                access.append(lesson[:i])
    tests = [""]
    cuts = []

    def signature(w):
        return tuple(ask(w+t) for t in tests)

    while True:
        groups = {}
        for w in access:
            groups.setdefault(signature(w), []).append(w)
        # Current equals must remain equal after every allowed next action.
        for members in groups.values():
            if len(members) < 2:
                continue
            candidates = {c+t:{w:ask(w+c+t) for w in members}
                          for c in LETTERS for t in tests}
            chosen = Scientist(tuple(members)).choose(candidates, {t:len(t) for t in candidates})
            if chosen is not None:
                row = candidates[chosen]
                a = members[0]
                b = next(w for w in members if row[w] != row[a])
                cuts.append((a,b,chosen,row[a],row[b]))
                tests.append(chosen)
                break
        else:
            reps = tuple(g[0] for g in groups.values())
            ids = {key:i for i,key in enumerate(groups)}
            fresh = next((w+c for w in reps for c in LETTERS if signature(w+c) not in ids),None)
            if fresh is None:
                edges = tuple(tuple(ids[signature(w+c)] for c in LETTERS) for w in reps)
                return Memory(reps,edges,tuple(map(ask,reps))),cuts,data
            access.append(fresh)


def tick(board,c):
    if c not in tuple(LETTERS):
        raise ValueError(c)
    return board.step(**{x:c==x for x in LETTERS[:-1]})
