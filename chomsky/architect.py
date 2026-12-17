"""Infer a grammar for repeated examples and lower parsed records to finite functions."""
from collections import defaultdict
from itertools import product
import json
import re


LEX = re.compile(r"[A-Za-z]+|[0-9]+|->|[^\s]")
DOMAIN = tuple(product(range(1, 10), repeat=2))


def infer(texts):
    # Positive induction within a family: one repeated example shape followed
    # by its unanswered prefix. Learn constants vs varying lexical classes.
    lines = [text.splitlines() for text in texts]
    if not lines or any(len(group) < 2 for group in lines):
        raise ValueError("Need examples followed by a question")
    examples = [LEX.findall(s) for group in lines for s in group[:-1]]
    queries = [LEX.findall(group[-1]) for group in lines]
    n = len(queries[0])
    if not n or any(len(row) != n for row in queries) or any(len(row) != n+1 for row in examples):
        raise ValueError("Incompatible record lengths")
    # A variable observed run length licenses a recursive rule. A corpus
    # with a single length instead produces a fixed repetition.
    lengths = {len(group)-1 for group in lines}
    shape = []
    for col in zip(*queries, *(row[:-1] for row in examples), strict=True):
        if all(v.isdigit() for v in col):
            shape.append("NUM")
        elif len(set(col)) == 1:
            shape.append(col[0])
        elif all(v.isalpha() for v in col):
            shape.append("WORD")
        else:
            raise ValueError("Mixed lexical classes")
    if shape.count("WORD") != 2 or shape.count("NUM") != 2 or not all(r[-1].isdigit() for r in examples):
        raise ValueError("This selector family needs two names and two numbers")
    if len(lengths) == 1:
        return [["session", *(["row", "NUM", "NL"]*next(iter(lengths))), "row"], ["row", *shape]]
    return [["session", "row", "NUM", "NL", "session"], ["session", "row"], ["row", *shape]]


def scan(text, rules):
    literal = set(rules[-1][1:])-{"WORD", "NUM"}
    words, classes = [], []
    for i, line in enumerate(text.splitlines()):
        if i:
            words.append("\n")
            classes.append("NL")
        for w in LEX.findall(line):
            if w.isdigit() and (len(w) != 1 or w == "0"):
                raise ValueError("The archived protocol uses digits 1 through 9")
            kind = w if w in literal else "NUM" if w.isdigit() else "WORD" if w.isalpha() else None
            if not kind:
                raise ValueError("Unknown delimiter "+w)
            words.append(w)
            classes.append(kind)
    return words, classes


def lower(tree, words, rules):
    rows = []
    def read(row):
        if row[0] != len(rules):
            raise ValueError("Invalid tree shape")
        fields = list(zip(rules[-1][1:], row[1:], strict=True))
        key = tuple(words[i] for kind,i in fields if kind == "WORD")
        pair = tuple(int(words[i]) for kind,i in fields if kind == "NUM")
        return key, pair

    if len(rules) == 2:
        for i in range(1, len(tree)-1, 3):
            rows.append((*read(tree[i]), int(words[tree[i+1]])))
        return rows, *read(tree[-1])
    while True:
        index, row, *tail = tree
        if index == 2:
            return rows, *read(row)
        answer, _, tree = tail
        rows.append((*read(row), int(words[answer])))


def project(key, mask):
    return tuple(word for i, word in enumerate(key) if mask & (1 << i))


def compile_map(frame, mask, latest):
    rows, key, pair = frame
    bindings = {}
    for address, args, output in (rows if latest else reversed(rows)):
        if output not in args:
            raise ValueError("Demonstration selected neither argument")
        # A tie does not distinguish the two hypotheses.
        if args[0] != args[1]:
            bindings[project(address, mask)] = args.index(output)
    return bindings, project(key, mask), pair


def evaluate(compiled):
    bindings, key, pair = compiled
    return pair[bindings[key]] if key in bindings else None


def encode(compiled):
    bindings, key, pair = compiled
    return json.dumps([[[list(k), v] for k,v in sorted(bindings.items())],
                       list(key), list(pair)], separators=(",", ":"), ensure_ascii=True)


def decode(packet):
    entries, key, pair = json.loads(packet)
    mapping = {tuple(k): v for k,v in entries}
    if (len(mapping) != len(entries) or any(type(v) is not int or v not in (0,1) for v in mapping.values())
            or len(pair) != 2 or any(type(v) is not int or v not in range(1,10) for v in pair)
            or not isinstance(key, list) or len(key) > 2
            or any(len(k) != len(key) or not all(isinstance(w,str) and w.isalpha() for w in k)
                   for k in [key, *mapping])):
        raise ValueError("Malformed compact selector")
    return mapping, tuple(key), tuple(pair)


def semantics(compiled):
    # Partition programs by all responses, not by whether this one query hit.
    mapping, key, _ = compiled
    return tuple(pair[mapping[key]] if key in mapping else None for pair in DOMAIN)


def candidates():
    return [dict(mask=mask, latest=latest, compact=compact)
            for mask, latest, compact in product(range(4), (False, True), (False, True))]


def apply(frame, rule):
    return compile_map(frame, rule["mask"], rule["latest"])


def measure(records, rule):
    right = wrong = unknown = size = original = 0
    for frame, text, expected in records:
        program = apply(frame, rule)
        wire = encode(program) if rule["compact"] else text
        if rule["compact"]:
            restored = decode(wire)
            if restored != program:
                raise ValueError("Compact representation changed a binding")
            program = restored
        got = evaluate(program)
        original += len(text.encode())
        size += len(wire.encode())
        if got is None:
            unknown += 1
        elif got == expected:
            right += 1
        else:
            wrong += 1
    utility = (right-3*wrong)/len(records) - .04*size/original
    return dict(correct=right, wrong=wrong, unknown=unknown, original_bytes=original,
                wire_bytes=size, utility=round(utility, 8))


def audit(records, rule):
    groups, aliases, collisions = defaultdict(dict), defaultdict(set), defaultdict(dict)
    for frame, text, expected in records:
        program = apply(frame, rule)
        signature = semantics(program)
        key = text.splitlines()[-1]
        aliases[signature].add(text)
        groups[key].setdefault(signature, text)
        collisions[key].setdefault(expected, text)
    witness = None
    for key, meanings in groups.items():
        if len(meanings) > 1:
            a, b = list(meanings)[:2]
            j = next(i for i in range(len(DOMAIN)) if a[i] != b[i])
            witness = dict(question=key, inputs=DOMAIN[j], outcomes=[a[j], b[j]],
                           left=meanings[a], right=meanings[b])
            break
    return dict(**measure(records, rule), distinct_queries=len(groups),
                conflicting_questions=sum(len(v)>1 for v in collisions.values()),
                functions=len(aliases), spellings=sorted(len(v) for v in aliases.values()),
                witness=witness)


def pack(program):
    """Text wire for the learned two-word variant. A question may name a missing key."""
    bindings, key, pair = program
    names = sorted(bindings)
    prefix = ";".join(" ".join(k)+":"+"XY"[bindings[k]] for k in names)
    address = str(names.index(key)) if key in bindings else " ".join(key)
    return prefix+"?"+address+":"+str(pair[0])+str(pair[1])


def unpack(wire):
    head, sep, tail = wire.partition("?")
    if not sep or not re.fullmatch(r"(?:[0-9]{1,3}|[A-Za-z]+ [A-Za-z]+):[1-9]{2}", tail):
        raise ValueError("Malformed question")
    mapping = {}
    for entry in head.split(";") if head else []:
        if not re.fullmatch(r"[A-Za-z]+ [A-Za-z]+:[XY]", entry):
            raise ValueError("Malformed declaration")
        name, side = entry.split(":")
        k = tuple(name.split())
        if k in mapping:
            raise ValueError("Duplicate key")
        mapping[k] = "XY".index(side)
    address, pair = tail.split(":")
    if address.isdigit():
        if int(address) >= len(mapping):
            raise ValueError("Missing address")
        key = list(mapping)[int(address)]
    else:
        key = tuple(address.split())
    program = mapping, key, tuple(map(int, pair))
    if pack(program) != wire:
        raise ValueError("Noncanonical wire")
    return program
