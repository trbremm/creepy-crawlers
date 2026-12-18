"""Run offline with python -m pandora.turing_stress."""
import json
from .seam_school import session, batch, partition, score, dna, sizes, cases


def study(seed):
    train, test = partition(seed)
    lessons = [dict(e, delay=i % 2) for i, e in enumerate(batch(train, True))]
    report = {}
    for name, gene in [('silent', dna.strain(seed, False)), ('active', dna.strain(seed)),
                       ('switch', dna.write(seed, True))]:
        state = session(gene, lessons)['saved']

        def exam(rows, delay=0, hold=False):
            packets = [dict(e, delay=delay, hold=hold) for e in batch(rows)]
            return session(gene, packets, state)['results']

        a, b = exam(test), exam(test, 1)
        same = sum(x[1] == y[0] for x, y in zip(a, b))
        if name == 'silent':
            assert same == len(test)
        report[name] = dict(links=sizes(state), shared=same,
                            whole=[score(test, r)['whole'] for r in (a, b, exam(test, 2))],
                            deep=score(cases(3), exam(cases(3)))['whole'])
        if name != 'active':
            continue
        report['conflicts'] = sum(t['answers'][0] != t['answers'][1] for t in test)
        frozen = [exam(test, d, True) for d in (0, 1)]
        report['held'] = [score(test, r)['whole'] for r in frozen]
        report['changed'] = sum(x != y for p, q in zip([a, b], frozen) for x, y in zip(p, q))
        ids = [i for i, e in enumerate(dna.grow(gene)['brain']['edges']) if e[3]]
        born = lost = 0
        rotated = []
        for packet, expected in zip(batch(test), a):
            pre = session(gene, [dict(packet, count=0)], state)['saved']
            def resume(saved, count):
                return session(gene, [dict(reset=False, observations=[], count=count)], saved)
            one = resume(pre, 1)
            two = resume(one['saved'], 1)
            assert one['results'][0]+two['results'][0] == expected
            for left, right in [(pre, one['saved']), (one['saved'], two['saved'])]:
                for j in ids:
                    x, y = left['field']['load'][j], right['field']['load'][j]
                    born += y > x
                    lost += y < x
            load = pre['field']['load']
            values = [load[j] for j in ids]
            for j, v in zip(ids, values[1:] + values[:1]):
                load[j] = v
            rotated.append(resume(pre, 2)['results'][0])
        report.update(born=born, lost=lost, rotated=score(test, rotated)['whole'],
                      rotation_changes=sum(x != y for x, y in zip(a, rotated)))
    return report


if __name__ == '__main__':
    print(json.dumps({s: study(s) for s in (11, 29, 47)}, indent=2))
