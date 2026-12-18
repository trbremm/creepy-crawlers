"""Audit how many ideal sensor patterns can reach distinct banks, after school."""
from .question_buds import BOOK


def reachable(trial):
    words = {tuple(1+int(v) if (mask >> j) & 1 else 0 for j,v in enumerate(w))
             for w in BOOK for mask in range(16)}
    audit = trial['audits']['live']
    if audit['root'] == [-1, -1]:
        return len(words), 1
    if audit['lost'] or audit['crossed']:
        raise ValueError('Need full physical links for this layout')
    splits = {i: (k,t,1+2*j) for j,(_,i,k,t) in enumerate(trial['births'])}

    def arrive(word):
        i = 0
        while i in splits:
            k,t,left = splits[i]
            i = left + int(word[k]>=t)
        return i

    return len(words), len(set(map(arrive,words)))


if __name__ == '__main__':
    import json
    from .cajal_school import ROOT
    for row in json.loads((ROOT/'results/2026-12-18/1858-curved-inquiry.json').read_text()):
        print(row['cone'], row['capacity'], row['seed'], reachable(row))
