"""Spatial contact populations drive four competing motor currents."""
from math import isfinite
from random import Random

from .branch_field import Field, neighbour


class MotorBranch:
    def __init__(self, card, tissue, seed):
        self.card, self.tissue = card, tissue
        self.rng = Random(seed)
        self.sites = {}
        self.weights = {}
        self.pending = None

    def mature(self):
        if self.sites:
            raise RuntimeError('Already developed')
        self.tissue.mature()
        contacts = self.tissue.contacts
        for p, local in contacts.items():
            channels = set(local)
            if self.card['spread']:
                for k in range(6):
                    channels.update(contacts.get(neighbour(p, k), ()))
            self.sites[p] = tuple(sorted(channels))

    def currents(self, signs):
        if not self.sites or len(signs) != 4 or any(x not in (-1, 0, 1) for x in signs):
            raise ValueError('Need mature tissue and four sensory currents')
        total = [0.] * 4
        active = []
        for p, channels in self.sites.items():
            key = p, tuple(signs[i] for i in channels)
            active.append(key)
            w = self.weights.get(key)
            if w:
                for i in range(4):
                    total[i] += w[i]
        return active, [v / len(active) for v in total]

    def act(self, signs, *, plastic=True):
        if self.pending is not None:
            raise RuntimeError('Missing consequence')
        active, drive = self.currents(signs)
        motor = max(range(4), key=drive.__getitem__)
        if plastic:
            if self.rng.random() < self.card['explore']:
                motor = self.rng.randrange(4)
            self.pending = active, motor, drive[motor]
        return motor

    def consequence(self, pulse, next_signs):
        if self.pending is None or not isfinite(pulse) or abs(pulse) > 1:
            raise ValueError('Need bounded consequence')
        active, motor, old = self.pending
        future = 0 if next_signs is None else max(self.currents(next_signs)[1])
        change = self.card['rate'] * (pulse + self.card['discount'] * future - old)
        for key in active:
            self.weights.setdefault(key, [0.] * 4)[motor] += change
        self.pending = None

    def checkpoint(self):
        if self.pending is not None:
            raise RuntimeError('Settle first')
        return dict(card=self.card, field=self.tissue.field.checkpoint(),
                    rng=self.rng.getstate(),
                    weights=[[p, x, w.copy()] for (p, x), w in sorted(self.weights.items())])

    @classmethod
    def restore(cls, state):
        from mendel.motor_branch import grow
        field = Field.restore(state['field'])
        net = grow(state['card'], field.ports, 0)
        if net.tissue.field.card != field.card:
            raise ValueError('Changed field')
        net.tissue.field = field
        net.mature()
        v, rng, spare = state['rng']
        net.rng.setstate((v, tuple(rng), spare))
        for p, x, w in state['weights']:
            key = tuple(p), tuple(x)
            if (key in net.weights or key[0] not in net.sites or
                    len(net.sites[key[0]]) != len(x) or any(t not in (-1, 0, 1) for t in x)
                    or len(w) != 4 or not all(map(isfinite, w))):
                raise ValueError('Invalid contact')
            net.weights[key] = w.copy()
        return net
