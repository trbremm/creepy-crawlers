"""Synthetic questions and independent numerical grading. Never passed to the router."""
from itertools import combinations
import random

SEEDS = (7919, 104729, 155921)
# (block, requested measurement, query). The router receives only the query.
TASKS = (
    ("public", "recover", "After hiding four bits, for how many rows do all starts with the same picture agree on the label?"),
    ("public", "swap", "Which sensors can trade places? Count all pairs preserving every output."),
    ("public", "forecast", "How many correct choices does a strict majority of the last eight make per context, summed over all contexts?"),
    ("near", "forecast", "Score correct rolling forecasts across shuffled events in each group."),
    ("near", "recover", "Count samples with unique recovery of the outcome despite a partial view."),
    ("near", "swap", "Measure channel symmetry by counting every harmless permutation of two wires."),
    ("mixed", "swap", "Count pairs of sensors with channel symmetry even where outputs differ across contexts."),
    ("mixed", "recover", "Under partial observation count rows allowing unique recovery from context alone."),
    ("mixed", "forecast", "For each context use rolling window forecasts and total the hits across contexts."),
    ("distant", "recover", "How many cases belong to pure buckets once the low nibble is discarded?"),
    ("distant", "forecast", "Within each prefix consult up to eight predecessors. How often does the winning side correctly anticipate the next event?"),
    ("distant", "swap", "How many two-pin rewires leave the entire truth table intact?"),
    ("decoy", "forecast", "Ignore channel symmetry. Count correct recent majority choices per context and sum them."),
    ("decoy", "swap", "Forget unique recovery. How many sensor pairs can trade places without altering any label?"),
    ("decoy", "recover", "Skip rolling forecasts. Count rows where all starts giving the same picture agree on the outcome."),
    ("outside", "flip", "How many directed single wire toggles reverse the label?"),
    ("outside", "flip", "Beyond channel symmetry count all individual bit inversions that alter outputs, including both directions."),
    ("outside", "flip", "Instead of rolling forecasts measure sensitivity by counting all directed crossings between labels at Hamming distance one."),
)


def world(seed):
    rng = random.Random(seed)
    weights = rng.choices([0, 1, 2, 3], k=9)
    threshold = sum(weights) // 2
    data = [(x, int(sum(w for i, w in enumerate(weights) if x & (1 << i)) > threshold))
            for x in range(512)]
    rng.shuffle(data)
    return data


def truth(method, rows):
    table = dict(rows)
    if method == "swap":
        def preserves(i, j):
            for x, y in rows:
                bits = list(f"{x:09b}")
                bits[i], bits[j] = bits[j], bits[i]
                if table[int("".join(bits), 2)] != y:
                    return False
            return True
        return sum(preserves(i, j) for i, j in combinations(range(9), 2))
    if method == "flip":
        return sum(a != b and (x ^ z).bit_count() == 1 for x, a in rows for z, b in rows)
    groups = [[v for x, v in rows if x // 16 == group] for group in range(32)]
    if method == "recover":
        return sum(len(group) for group in groups if min(group) == max(group))
    assert method == "forecast"
    return sum(group[max(0, i-8):i].count(v) * 2 > min(i, 8)
               for group in groups for i, v in enumerate(group) if i >= 2)
