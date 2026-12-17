"""Question switches during two river transits. No packet metadata reaches Relay.tick."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path

from mendel.branch_field import grow_relay, relay, grow_question, question
from volumes.branch_field import neighbour
from .branch_school import PATHS, QUESTIONS, train


def first_walks(row):
    paths = []
    for i, port in enumerate(row['ports']):
        path = [tuple(port)]
        for direction in row['walks'][row['order'][512+128*i]]:
            path.append(neighbour(path[-1], int(direction)))
        paths.append(path)
    return paths


def run(net, a, b, gap, before, after):
    """External observer records both reply times and unassignable collisions."""
    net.field.settle(before, cut=True)
    responses = [[], []]
    collision = shared_reply = False
    for t in range(max(len(a), gap+len(b))):
        if t == gap:
            net.field.settle(after, cut=True)
        x = a[t] if t < len(a) else None
        y = b[t-gap] if 0 <= t-gap < len(b) else None
        active = {x, y} - {None}
        collision |= x == y and x is not None
        for site, value in net.tick(active).items():
            if x == y:
                shared_reply = True
            else:
                responses[int(site == y)].append((t, value))
    net.tick(())  # one empty tick between independent cases for this lag-one card
    return responses, collision, shared_reply


def correct(events, i, gap, before, after):
    if len(events) != 1:
        return False, False
    t, sign = events[0]
    return sign == before[i], sign == (before if t < gap else after)[i]


def assay(row, routes=('valve', 'forward', 'all', 'open', 'flip')):
    walks = first_walks(row)
    questions = tuple(QUESTIONS.values())
    counts = defaultdict(Counter)
    examples = []
    for route in routes:
        net = (grow_question(question(route[1:]), row['ports']) if route.startswith('+')
               else grow_relay(relay(route), row['ports']))
        train(row, net.field)
        for gap, k, switch in product((1, 2, 8), range(3), (0, 1)):
            before, after = questions[k], questions[(k+switch) % 3]
            first = [run(net, a, (), gap, before, after)[0][0] for a in walks]
            second = [run(net, (), b, gap, before, after)[0][1] for b in walks]
            for i, j in product(range(4), repeat=2):
                paths = walks[i], walks[j]
                events, collision, ambiguous = run(net, *paths, gap, before, after)
                launch, arrival = correct(events[0], i, gap, before, after)
                follower = correct(events[1], j, gap, after, after)[0]
                solo_a = correct(first[i], i, gap, before, after)[1]
                solo_b = correct(second[j], j, gap, after, after)[0]
                current = arrival and follower and not ambiguous
                original = launch and follower and not ambiguous
                group = 'repeat' if i == j else 'distinct'
                result = counts[f'{route}/{group}/{gap}/{switch}']
                result.update(dict(n=1, launch=int(original), arrival=int(current),
                                   changed=int(before[i] != after[i]),
                                   late_only=int(current and not original),
                                   early_only=int(original and not current),
                                   collision=int(collision), ambiguous=int(ambiguous),
                                   solo=int(solo_a and solo_b),
                                   lost=int(solo_a and solo_b and not current),
                                   rescued=int(current and not (solo_a and solo_b)),
                                   silent_second=int(not events[1] and not ambiguous),
                                   multiple_second=int(len(events[1]) > 1 and not ambiguous)))
                if (not examples and route == 'valve' and i != j and current and not original
                        and not collision and solo_a and solo_b):
                    examples.append(dict(inlets=[i,j], gap=gap, before=before, after=after,
                                         events=events, alone=[first[i],second[j]]))
    return dict(seed=row['seed'], counts=counts, example=examples)


def total(rows, route, group='distinct', switch=0, gaps=(1, 2, 8)):
    result = Counter()
    for row in rows:
        for gap in gaps:
            result.update(row['counts'][f'{route}/{group}/{gap}/{switch}'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path)
    parser.add_argument('--trace', action='store_true')
    args = parser.parse_args()
    routes = (('valve', '+valve', '+forward', '+all', '+flip') if args.trace
              else ('valve', 'forward', 'all', 'open', 'flip'))
    rows = [assay(row, routes) for row in json.loads(PATHS.read_bytes()) if args.trace or row['seed'] >= 237]
    for route in routes:
        for switch in (0, 1):
            print(route, switch, dict(total(rows, route, switch=switch)))
    if args.save:
        args.save.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n',encoding='utf8')
