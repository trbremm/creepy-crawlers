"""Advisory search over glosses. Never used to select a drawing reference."""
from collections import defaultdict
import math
import re

from .descriptions import STOP


def features(text):
    previous = None
    for m in re.finditer("[a-z]+", text.lower()):
        word = m[0]
        if word in STOP:
            previous = None
            continue
        key = word.removesuffix("s") if len(word) > 3 else word
        yield key, m.span()
        if previous and text[previous[2]:m.start()].isspace():
            yield previous[0]+" "+key, (previous[1], m.end())
        previous = (key, m.start(), m.end())


class Search:
    def __init__(self, reader):
        self.rows = reader.rows
        self.postings = defaultdict(set)
        self.length = {}
        for sid, row in self.rows.items():
            terms = set(k for k,_ in features(row["description"]))
            self.length[sid] = sum(" " not in k for k in terms)
            for k in terms:
                self.postings[k].add(sid)
        self.average = sum(self.length.values())/len(self.rows) or 1

    def rank(self, query, method="pairs"):
        if method not in ("overlap", "rare", "pairs") or not 1 <= len(query) <= 160:
            raise ValueError("Check search method and request length")
        scores = defaultdict(float)
        for key in sorted(set(k for k,_ in features(query))):
            if " " in key and method != "pairs":
                continue
            hits = self.postings.get(key, ())
            weight = math.log((len(self.rows)+1)/(len(hits)+.5))
            for sid in hits:
                scores[sid] += 1 if method == "overlap" else weight/(.7+.3*self.length[sid]/self.average)
        return sorted(scores, key=lambda sid: (-scores[sid],sid))

    def explain(self, query):
        found = []
        terms = dict(features(query))
        for sid in self.rank(query)[:5]:
            row = self.rows[sid]
            matched = [dict(term=k, query=terms[k], source=span)
                       for k,span in features(row["description"]) if k in terms]
            found.append(dict(**row, matched=matched))
        return dict(request=query, candidates=found, advisory=True)
