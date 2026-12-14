"""Two experimental front ends for volumes.engine. One tick per transaction or poll."""
from fractions import Fraction

from language_shelf.clause import module, S, F, ZERO, ONE
from volumes import engine
from volumes.genome import node, link


class Board:
    def __init__(self, inputs, nodes, **outputs):
        self.genome = dict(version=1, entry="board", cases=[],
                           modules=dict(board=module(inputs, nodes, **outputs)))
        self.program = engine.Compiler(self.genome).build(prune_dead=True)
        self.reset()

    def reset(self):
        self.run = engine.Runner.from_program(self.program)

    def step(self, **row):
        out = self.run.step((slot, engine.value_as(row[k], t))
                            for k, (slot, t) in self.program["inputs"].items())
        return {k: int(Fraction(v)) for k, v in zip(self.program["outputs"], out)}


def permit(consume=False, receipts=True):
    """Owner 0 free, positive busy, -1 empty. Serial one-hot operations."""
    n = {}

    def put(name, op, *args):
        n[name] = node(op, *args)
        return name + ".out"

    def different(name, a, b):
        neg = put(name+"neg", "half", a)
        diff = put(name+"diff", "add", neg, b)
        return put(name+"ne", "nonzero", diff)

    old, serial = link("owner"), link("serial")
    busy = put("busy", "nonzero", old)
    ask = put("ask", "select", "@claim", "@actor", ZERO)
    granted = put("grant", "select", busy, ZERO, ask)
    yes = put("yes", "nonzero", granted)
    count = put("serial", "add", serial, put("inc", "select", yes, ONE, ZERO))
    token = put("token", "select", yes, count, ZERO)
    after = put("cancelled", "select", "@cancel", ZERO, old)
    after = put("finished", "select", "@finish", {"value": -int(consume)}, after)
    if receipts:
        after = put("fresh", "select", different("id", serial, "@receipt"), old, after)
    after = put("mine", "select", different("who", old, "@actor"), old, after)
    empty = different("stock", old, {"value": -1})
    fill = put("fill", "select", "@refill", ZERO, old)
    update = put("update", "select", empty, after, fill)
    owner = put("owner", "select", yes, granted, update)
    return Board(dict(actor=S, receipt=S, claim=F, cancel=F, finish=F, refill=F),
                 n, owner=owner, token=token)


def transact(board, action, actor=1, receipt=0):
    actions = ("claim", "cancel", "finish", "refill")
    if action not in actions or actor < 1:
        raise ValueError("one action and a positive actor required")
    return board.step(actor=actor, receipt=receipt, **{k: action == k for k in actions})


# Each stack instruction consumes typed ports and returns one port.
BASE = {"total": ("R", "S"), "add": ("SS", "S"), "sign": ("S", "S")}
FULL = dict(BASE, union=("RR", "R"))


def grammar(ops):
    return ["A B C ... each push R (fixed-width keyed rows, absent 0, vote +/-1)",
            "postfix, finish with one S, use each input once in order"] + [
        f"{word} {args} -> {out}" for word, (args, out) in ops.items()]


def sentences(groups, length, ops):
    """Generate legal programs directly, preserving leaf order."""
    def grow(i, stack, words):
        if len(words) == length:
            if i == groups and stack == "S":
                yield " ".join(words)
            return
        if i < groups:
            yield from grow(i+1, stack+"R", words+[chr(65+i)])
        for word, (args, out) in ops.items():
            if stack.endswith(args):
                yield from grow(i, stack[:-len(args)]+out, words+[word])
    yield from grow(0, "", [])


def poll(words, width, ops=FULL):
    """Compile postfix to scalar wires. Immutable, consistent keyed votes only."""
    ports, n, stack = {}, {}, []
    groups = 0

    def emit(op, *args):
        key = "wire"+str(len(n))
        n[key] = node(op, *args)
        return key+".out"

    for word in words.split():
        if word == chr(65+groups):
            keys = [word+str(i) for i in range(width)]
            ports.update(dict.fromkeys(keys, S))
            stack.append(("R", ["@"+k for k in keys]))
            groups += 1
            continue
        if word not in ops:
            raise ValueError("unavailable instruction or out of order input: "+word)
        args, out = ops[word]
        if not "".join(t for t, _ in stack).endswith(args):
            raise ValueError("missing adapter before "+word)
        vals = [v for _, v in stack[-len(args):]]
        del stack[-len(args):]
        if word == "total":
            result = ZERO
            for v in vals[0]:
                result = emit("add", result, v)
        elif word == "sign":
            result = emit("clip", vals[0], ONE)
        elif word == "add":
            result = emit("add", *vals)
        elif word == "union":
            result = [emit("select", emit("nonzero", x), x, y)
                      for x, y in zip(*vals)]
        else:
            raise ValueError(word)
        stack.append((out, result))
    if len(stack) != 1 or stack[0][0] != "S":
        raise ValueError("need one scalar")
    board = Board(ports, n, answer=stack[0][1])
    board.shape = groups, width
    return board


def read(board, *rows):
    groups, width = board.shape
    if len(rows) != groups or any(len(row) != width for row in rows):
        raise ValueError("wrong shape")
    for col in zip(*rows):
        if not set(col) <= {-1, 0, 1} or (-1 in col and 1 in col):
            raise ValueError("conflicting or nonunit reports")
    return board.step(**{chr(65+i)+str(j): x for i, row in enumerate(rows)
                         for j, x in enumerate(row)})["answer"]
