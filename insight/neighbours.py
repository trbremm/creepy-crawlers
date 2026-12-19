"""Fit study retrieval against hidden Librarian contacts. Suggestions only."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import log, sqrt
import re

FIELDS = ("title", "question", "parts", "mechanism")
# Simpler masks win ties. Links, file names and identifiers are not features.
MASKS = (("parts",), ("title",), ("question",), ("mechanism",),
         ("title", "question"), ("title", "parts"), FIELDS)


def features(gene):
    def tokens(value):
        return sorted(set(re.findall(r"[a-z]{3,}", value.lower())))
    return {f: tokens(" ".join(gene[f]) if f == "parts" else gene.get(f, ""))
            for f in FIELDS}


def neighbours(rows, fields):
    """Cosine similarity over distinct words. Never look at comparison labels here."""
    terms = {key: set().union(*(row[f] for f in fields)) for key, row in rows.items()}
    frequency = Counter(t for ts in terms.values() for t in ts)
    weights = {t: log(len(rows)/n)**2 for t, n in frequency.items()}
    norm = {k: sqrt(sum(weights[t] for t in sorted(ts))) for k, ts in terms.items()}
    postings = defaultdict(list)
    for k in sorted(terms):
        for t in sorted(terms[k]):
            if weights[t]:
                postings[t].append(k)
    ranking = {}
    for k in sorted(terms):
        scores = Counter()
        for t in sorted(terms[k]):
            for peer in postings[t]:
                if peer != k:
                    scores[peer] += weights[t]
        ranking[k] = sorted(scores, key=lambda p: (-scores[p]/norm[p], p))
    return ranking


def train(rows, labels, pending):
    """Choose one field mask on discovery queries. Test once per public snapshot."""
    keys = sorted(rows)
    test = [k for k in sorted(pending) if sha256(k.encode()).digest()[0] < 64]
    fit = sorted(set(pending) - set(test))
    if len(test) < 10 or len(fit) < 10:
        return dict(status="insufficient examples"), {}

    def hits(ranking, queries):
        return sum(bool(set(ranking[k][:3]) & labels[k]) for k in queries)

    models = [(mask, neighbours(rows, mask)) for mask in MASKS]
    # Generic part labels leave large ties. Compare a lexical tie break
    # within each identical set of parts, without using peer identities.
    groups = defaultdict(list)
    for k in keys:
        groups[tuple(rows[k]["parts"])].append(k)
    for fields, content in models[1:]:
        refined = {}
        for k in keys:
            same = set(groups[tuple(rows[k]["parts"])]) - {k}
            shared = [p for p in content[k] if p in same]
            refined[k] = shared + [p for p in models[0][1][k] if p not in shared]
        models.append((("same-parts-first", *fields), refined))
    mask, ranking = max(models, key=lambda m: hits(m[1], fit))
    # Rotate candidate identities, leaving list sizes and labels fixed.
    rotated = dict(zip(keys, keys[1:] + keys[:1]))
    wrong = {k: [rotated[p] for p in ranking[k][:3]] for k in test}
    score, control = hits(ranking, test), hits(wrong, test)
    base = hits(models[0][1], test)
    accepted = score > control and score > base
    report = dict(status="suggestions" if accepted else "inconclusive",
                  fields=list(mask), fit=len(fit), fit_hits=hits(ranking,fit),
                  held_out=len(test), hits=score, rotated=control, parts_only=base)
    exams = {}
    for key in sorted(pending):
        top = ranking[key][:3]
        row = dict(split="test" if key in test else "fit", retrieved=top,
                   recovered=sorted(set(top) & labels[key]))
        if accepted:
            # One unlinked lead among the top three at most. A miss remains a miss.
            new = [p for p in top if p not in labels[key]]
            if new:
                row["suggestion"] = new[0]
        exams[key] = row
    return report, exams
