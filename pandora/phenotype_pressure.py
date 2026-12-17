"""Does a single bud change subsequent writes to a Mendel unary strand?"""
import json
import torch
from .council_harmonics import Growing, Unary, anatomy, births, SEED, drive, isolate


def run(pattern, swap, export=False):
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    host = Growing(c, K, F, SEED, length[:1, 0], bend[:1, pattern], ['both'])
    twins = {'live': host}
    result = dict(pattern=pattern, swap=swap, start=c.write(host.lengths[0].tolist()))
    history = []
    writes = {'live': history}
    for _, block in drive('repeat'):
        for force in block:
            for name, h in twins.items():
                h.wave(force.flip(0) if swap else force)
                h.breathe()
                old = h.lengths.clone()
                h.learn(torch.tensor([.1]))
                if not torch.equal(old, h.lengths):
                    writes[name].append([h.t, *h.lengths[0].tolist()])
            if len(twins) == 1 and host.count.item():
                result.update(birth=host.t, site=host.parents[0, 0].item())
                host.tissue.zero_()
                twins.update(sham=isolate(host, True), cut=isolate(host))
                for key in ('sham', 'cut'):
                    writes[key] = history.copy()
            if 'cut' in twins:
                for attr in ('x', 'charge', 'tips', 'lengths'):
                    a = getattr(host, attr)
                    assert torch.equal(a, getattr(twins['sham'], attr))
                    b = getattr(twins['cut'], attr)
                    if attr == 'x':
                        a, b = a[:, :host.n], b[:, :host.n]
                    if not torch.equal(a, b) and attr not in result:
                        result[attr] = dict(tick=host.t, delta=(a-b).abs().max().item())
    result['writes'] = writes
    result['strand'] = {k: c.write(z.lengths[0].tolist()) for k,z in twins.items()}
    for k,z in twins.items():
        assert c.read(result['strand'][k]) == z.lengths[0].tolist()
    if export:
        # Same two inherited fields as bud_life.inherit, for a single pair.
        result['cards'] = [
            dict(strand=result['strand'][k], seed=(0.2 * twins[k].bend[0, c.docks]).tolist())
            for k in ('live', 'cut')
        ]
    return result


if __name__ == '__main__':
    torch.set_num_threads(1)
    with torch.no_grad():
        print(json.dumps([run(i, s) for i in range(2) for s in (False, True)], indent=2))
