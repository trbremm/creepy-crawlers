"""Which anonymous moves could be flips of independent switches? Python 3.10+."""
from collections import Counter
from itertools import combinations, permutations

NAMES = 'HCFAGDBE'
PAIRS = tuple(combinations(sorted(NAMES), 2))


def predicted(code):
    # No coordinates or move labels supplied by the observed world.
    return frozenset(a+b for a,b in PAIRS if (code[a] ^ code[b]).bit_count() == 1)


def world(links):
    return frozenset(''.join(sorted((NAMES[i], NAMES[j]))) for i,j in links)


def audit(name, links, candidates):
    assert set(Counter(''.join(links)).values()) == {3}
    print(name, ' '.join(sorted(links)))
    print('full fits', candidates[links], 'best number of links matched',
          max(len(g & links) for g in candidates), 'of', len(links))
    counts = Counter()
    examples = {}
    for x,y in combinations(sorted(links), 2):
        if set(x) & set(y):
            continue
        seen = links - {x,y}
        possible = sorted(' '.join(sorted(g-seen)) for g in candidates if seen <= g)
        counts[len(possible)] += 1
        examples.setdefault(len(possible), (x,y,possible))
        if links in candidates:
            assert x+' '+y in possible
    assert sum(counts.values()) == 42
    for n in sorted(counts):
        x,y,options = examples[n]
        print(counts[n], 'cases with', n, 'completions. Example: hide', x,y,
              'possible:', options or 'none')


if __name__ == '__main__':
    candidates = Counter(predicted(dict(zip(sorted(NAMES), p))) for p in permutations(range(8)))
    print('assignments', candidates.total(), 'distinct maps', len(candidates),
          'assignments per map', sorted(set(candidates.values())))
    # Two four-stop circuits connected at matching stops.
    cube = world([(i, i//4*4+(i+1)%4) for i in range(8)] + [(i,i+4) for i in range(4)])
    shortcut = world([(i, (i+1)%8) for i in range(8)] + [(i,i+4) for i in range(4)])
    for name,links in [('two squares',cube),('shortcut ring',shortcut)]:
        audit(name,links,candidates)

    shared = cube & shortcut
    print('Same visible links:', *sorted(shared))
    print('Predicted by all fitting switch maps:', [sorted(g-shared) for g in candidates if shared <= g])
    print('Actual in two squares:', sorted(cube-shared), 'in shortcut ring:', sorted(shortcut-shared))
