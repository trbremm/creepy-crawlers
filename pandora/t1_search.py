"""Bounded search over the same gene vocabulary available to the hive."""

from itertools import combinations, product
import json


def repair(ask, name_options, readout, lessons, rounds):
    original = rounds[-1]["gene"]
    if not rounds[-1]["errors"]:
        return original
    domain = [name_options, range(1, 11), range(1, 9), range(1, 9)]
    checked = 0
    for changes in range(1, len(domain) + 1):
        passing = []
        for mask in combinations(range(len(domain)), changes):
            choices = [
                [v for v in possible if v != original[i]]
                if i in mask
                else [original[i]]
                for i, possible in enumerate(domain)
            ]
            for gene in product(*choices):
                if gene[3] > gene[2]:
                    continue
                checked += 1
                if all(readout(gene, frames)[-1] == label for frames, label in lessons):
                    passing.append(list(gene))
        if passing:
            grammar = "root ::= " + " | ".join(
                json.dumps(str(i)) for i in range(len(passing))
            )
            selected = int(
                ask(
                    "Select a candidate index. These are the closest compiled variants "
                    "that match both training outcomes. Prefer one that can tolerate noisy "
                    "observations. Choose only an index.",
                    json.dumps(
                        dict(parent=original, candidates=dict(enumerate(passing)))
                    ),
                    12,
                    grammar=grammar,
                )
            )
            if selected not in range(len(passing)):
                raise ValueError("Unknown mutation")
            picked = passing[selected]
            rounds.append(
                dict(
                    gene=picked,
                    checked=checked,
                    changes=changes,
                    choices=passing,
                    selected=selected,
                    errors=[],
                )
            )
            return picked
    return original
