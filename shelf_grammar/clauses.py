"""Source fixture and independent checker. The experimenter alone sees compiler state."""
import json
import sys
from pathlib import Path
from collections import deque
from language_shelf.clause import BASE, PAUSE, STOP, build, parse
from language_shelf.check import BITS, sentences
from volumes.memory_classes import explore, refine

HERE = Path(__file__).parent
SMALL = [('hungry', '', '111'), ('feedLight', '', '101'), ('feedBeetle', '', '011'),
         ('unless', PAUSE, '111'), ('stop', STOP, '111'), ('follow', BASE, '111')]
WIDE = [('blank'+bits, '', bits) for bits in BITS] + [
    ('say'+str(i), text, '111') for i, (text, *_) in enumerate(sentences())]


def source(events):
    program = build()
    names = tuple(program['inputs'])
    rows = []
    for _, text, bits in events:
        frame = dict(parse(text), askTarget=False, p0=2, p1=7, p2=-4,
                     **{'h'+str(i): int(b) for i, b in enumerate(bits)})
        rows.append(tuple(frame[k] for k in names))
    roots, edges, _ = explore({'clause': program}, names, rows)
    index = list(program['outputs']).index('active')
    return roots['clause'], {s: {i: (int(moves[row][0][index]), moves[row][1])
                                  for i, row in enumerate(rows)} for s, moves in edges.items()}


def export(events):
    root, edges = source(events)
    states = {s: i for i, s in enumerate(edges)}
    assert states[root] == 0
    table = [[str(value), states[nxt]] for moves in edges.values() for value, nxt in moves.values()]
    return dict(types=dict(event=[e[0] for e in events], bit=['0','1']),
                inputs=dict(cue='event'), goal='bit', parts=[
                    dict(id='clause', args=['event'], out='bit', states=len(edges), table=table,
                         note='Current pursuit from the existing clause compiler'),
                    dict(id='lag', args=['bit'], out='bit', states=2,
                         table=[[str(prev), now] for prev in range(2) for now in range(2)],
                         note='Report the previous tick, initially zero')])


def verify(events, part, delay):
    root, edges = source(events)
    # Product against original compiler, using neither the exported source nor JS checker.
    start = (root, 0, 0)
    todo, paths, graph = deque([start]), {start: []}, {}
    while todo:
        key = todo.popleft()
        state, old, pred = key
        moves = graph[state,old] = {}
        for i, (act, dest) in edges[state].items():
            expected = old if delay else act
            out, after = part['table'][pred*len(events)+i]
            if str(expected) != out:
                raise AssertionError(paths[key]+[events[i][0]])
            prev = act if delay else 0
            moves[i] = expected, (dest, prev)
            pair = dest, prev, after
            if pair not in paths:
                paths[pair] = paths[key]+[events[i][0]]
                todo.append(pair)
    minimum = len(set(refine(graph).values()))
    assert minimum == part['states']
    return dict(minimum=minimum, pairs=len(paths), transitions=len(paths)*len(events))


if __name__ == '__main__':
    if '--verify' in sys.argv:
        results = json.loads((HERE/'memory_results.json').read_text())
        for key, events, delay in [('silent', SMALL, False), ('delayed', SMALL, True), ('wide', WIDE, False),
                                   ('two', SMALL[:-1], False),
                                   ('bothQuiet', [e for e in SMALL[:-1] if e[0]!='feedBeetle'], False),
                                   ('restricted', [e for e in SMALL if e[0]!='feedBeetle'], False)]:
            print(key, verify(events, results[key]['gene'], delay))
    else:
        for name, events in [('silent', SMALL), ('wide', WIDE)]:
            (HERE/(name+'.json')).write_text(json.dumps(export(events),separators=(',',':'))+'\n')
