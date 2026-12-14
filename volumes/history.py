"""Minimum memory for a complete finite tree of consumer observations."""
from dataclasses import dataclass
from itertools import combinations, product

from .calculus import Vertex


@dataclass
class Minimum:
    representatives: tuple
    first: Vertex
    last: Vertex
    slots: int
    conflict: tuple | None


def suffix_memory(samples):
    """samples[word] is the last output. Never pad a short reset history with zero."""
    conflict = None
    for slots in range(max(map(len, samples))):
        seen = {}
        for word, answer in samples.items():
            previous = seen.setdefault(word[-slots-1:], word)
            if samples[previous] != answer:
                conflict = previous, word
                break
        else:
            return slots, conflict
    raise ValueError("Inconsistent tree")


def minimum(alphabet, samples):
    """Exact for all nonempty words through H, unconstrained thereafter.

    Each residual is indexed by a prefix and the remaining number of ticks
    observed. Retain a prefix only if no earlier representative extends it.
    """
    alphabet = tuple(alphabet)
    if not samples or not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("Need samples and distinct input symbols")
    h = max(map(len, samples))
    if (not h or () in samples or
            len(samples) != sum(len(alphabet)**d for d in range(1, h+1)) or
            any(x not in alphabet for word in samples for x in word)):
        raise ValueError("Supply the complete tree through one horizon")
    # sig[p][d] identifies all outputs over continuations of length 1..d.
    # Empty observations constrain no successor.
    ids, sig = {}, {}
    for length in reversed(range(h)):
        for p in product(alphabet, repeat=length):
            sig[p] = [0]
            children = [p + (x,) for x in alphabet]
            for d in range(1, h-length+1):
                key = tuple((samples[q], sig[q][d-1] if d > 1 else 0) for q in children)
                sig[p].append(ids.setdefault(key, len(ids)+1))

    reps, first, last = [], {}, {}
    for length in range(h):
        for p in product(alphabet, repeat=length):
            if sig[p][-1] in first:
                continue
            index = len(reps)
            reps.append(p)
            for view in sig[p]:
                first.setdefault(view, index)
                last[view] = index

    def machine(choices, label):
        moves = {}
        for i, p in enumerate(reps):
            for x in alphabet:
                child = p + (x,)
                view = sig[child][-1] if child in sig else 0
                moves[i, x] = choices[view], samples[child]
        return Vertex(alphabet, tuple(dict.fromkeys(samples.values())), 0,
                      lambda s, x: moves[s, x], label)

    slots, conflict = suffix_memory(samples)
    return Minimum(tuple(reps), machine(first, "first"), machine(last, "last"),
                   slots, conflict)


def errors(vertex, samples):
    """Check all supplied edges from reset, including every interior tick."""
    for word, answer in samples.items():
        prediction = vertex.run(word)[-1]
        if prediction != answer:
            yield word, prediction, answer


def separators(alphabet, samples, representatives):
    """Check the lower bound directly on raw observations, independent of tree IDs."""
    horizon = max(map(len, samples))
    for a, b in combinations(representatives, 2):
        for d in range(1, horizon - max(len(a), len(b)) + 1):
            tail = next((w for w in product(alphabet, repeat=d)
                         if samples[a+w] != samples[b+w]), None)
            if tail is not None:
                yield a, b, tail
                break
        else:
            raise ValueError(f"No separating continuation for {a} and {b}")


def export_table(result):
    """Serialize the first completion. State numbers follow representative order."""
    v = result.first
    return dict(inputs=v.inputs, outputs=v.outputs, slots=result.slots,
                representatives=result.representatives,
                moves=[[v.step(i, x) for x in v.inputs]
                       for i in range(len(result.representatives))])


def load_table(table):
    """Load a trusted exported table as a finite calculus vertex, reset at row zero."""
    alphabet = tuple(table["inputs"])
    moves = {(i, x): tuple(move) for i, row in enumerate(table["moves"])
             for x, move in zip(alphabet, row, strict=True)}
    return Vertex(alphabet, tuple(table["outputs"]), 0, lambda s, x: moves[s, x], "summary")
