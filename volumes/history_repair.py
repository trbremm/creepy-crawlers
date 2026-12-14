"""Experimental successor selection for bounded history tables."""
from .calculus import Vertex
from .history import minimum, separators


def repair(alphabet, samples, read):
    """Assume the representatives suffice. Reject unknown answers, verify separately."""
    fit = minimum(alphabet, samples)
    reps = fit.representatives
    probes = sorted({t for _, _, t in separators(alphabet, samples, reps)},
                    key=lambda t: (len(t), t))
    extra = {}
    moves = {}
    for i, p in enumerate(reps):
        for x in alphabet:
            child = p + (x,)
            possible = list(range(len(reps)))
            # Use free answers before spending another reset.
            for tail in sorted(probes, key=lambda t: child+t not in samples):
                if len(possible) == 1:
                    break
                outcomes = {j: samples[reps[j]+tail] for j in possible if reps[j]+tail in samples}
                if len(set(outcomes.values())) < 2:
                    continue
                q = child + tail
                if q not in samples and q not in extra:
                    extra[q] = read(q)
                y = samples[q] if q in samples else extra[q]
                possible = [j for j in possible if j not in outcomes or outcomes[j] == y]
            if len(possible) != 1:
                raise ValueError((child, possible))
            moves[i, x] = possible[0], samples[child]
    return Vertex(alphabet, fit.first.outputs, 0, lambda s, x: moves[s, x], "patched"), extra
