"""Plastic afferent traces and contact inhibition in a sparse cubic volume."""
from mendel.branch_field import validate

STEPS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def neighbour(site, k):
    x, y, z = site
    a, b, c = STEPS[k]
    return x+a, y+b, z+c


class Field:
    def __init__(self, card, ports):
        self.card = validate(card)
        self.ports = tuple(map(tuple, ports))
        if (len(set(self.ports)) != 4 or
                any(len(p) != 3 or any(type(x) is not int for x in p) for p in self.ports)):
            raise ValueError('Expected four distinct lattice contacts')
        self.tissue = {}
        self.question = None

    def develop(self, origin, walk):
        """One distinct chemical species per inlet. Deposit only on contact."""
        channel = self.ports.index(tuple(origin))
        site = self.ports[channel]
        for k in walk:
            cell = self.tissue.setdefault(site, [0]*10)
            cell[channel] += 1
            cell[4+k] += 1
            site = neighbour(site, k)
        self.tissue.setdefault(site, [0]*10)[channel] += 1
        self.question = None

    def settle(self, question, *, identity=False, cut=False, fixed=None, block=None):
        """Apply a uniform bias. No stored site answers."""
        q = tuple(question)
        if len(q) != 4 or any(x not in (-1, 1) for x in q):
            raise ValueError('Expected four signed polarities')
        self.question, self.identity, self.cut, self.fixed = q, identity, cut, fixed
        # A signed lateral field returns one bond per tick. Active contacts
        # clamp their own polarity. Silent contacts may relay, never emit.
        self.returning = {}
        if cut or fixed is not None:
            return
        silent = {}
        for site in self.tissue:
            if site == block:
                continue
            drive = self.current(site)
            if drive:
                self.returning[site] = drive
            else:
                target = self.outlet(site)
                if target is not None:
                    silent[site] = target
        for _ in range(self.card['reach']-1):
            incoming = {p: self.returning[t] for p, t in silent.items() if t in self.returning}
            if not incoming:
                break
            self.returning.update(incoming)
            for p in incoming:
                del silent[p]

    def outlet(self, site):
        cell = self.tissue[site]
        threshold = sum(cell[:4])
        for k, strength in enumerate(cell[4:]):
            if 2*strength > threshold:
                return neighbour(site, k)
        return None

    def current(self, site, question=None):
        cell = self.tissue.get(site)
        if cell is None or any(sum(abs(a-b) for a, b in zip(site, p)) < self.card['clearance']
                               for p in self.ports):
            return 0
        q = self.question if question is None else question
        active = [s for s, n in zip(q, cell[:4]) if n >= self.card['threshold']]
        # Opposing currents veto local firing. Unsupported cells stay silent.
        if not active or (self.identity and len(active) > 1):
            return 0
        return active[0] if abs(sum(active)) == len(active) else 0

    def contact(self, site):
        """One input impulse, a local collateral, then the return current."""
        if self.question is None:
            raise RuntimeError('Supply a question after development')
        drive = self.current(site)
        if self.cut or not drive:
            return drive, None
        if self.fixed is not None:
            return drive, self.fixed.get(site)
        other = self.outlet(site)
        if self.returning.get(other) == drive:
            return drive, other
        return drive, None

    def excite(self, site):
        """No input identity, trajectory, terminal marker or clock."""
        drive, inhibited = self.contact(site)
        return drive if inhibited is None else 0

    def checkpoint(self):
        """Development boundary. Reapply the external question after loading."""
        return dict(version=1, card=self.card.copy(), ports=self.ports,
                    tissue=[[p, v.copy()] for p, v in self.tissue.items()])

    @classmethod
    def restore(cls, state):
        if state['version'] != 1:
            raise ValueError('Unknown checkpoint')
        tissue = cls(state['card'], state['ports'])
        for p, v in state['tissue']:
            if (len(p) != 3 or any(type(x) is not int for x in p) or len(v) != 10 or
                    any(type(x) is not int or x < 0 for x in v) or
                    sum(v[4:]) > sum(v[:4]) or tuple(p) in tissue.tissue):
                raise ValueError('Invalid cell')
            tissue.tissue[tuple(p)] = v.copy()
        return tissue


class Relay:
    """One inhibition wave per tick. No path, origin or end marker."""
    def __init__(self, field, route, lag):
        self.field = field
        self.route = route
        self.pending = [set() for _ in range(lag)]

    def permits(self, site, k, target):
        if self.route == 'all':
            return True
        here = self.field.tissue.get(site)
        forward = here[4+k] if here else 0
        if self.route == 'forward':
            return forward > 0
        there = self.field.tissue.get(target)
        reverse = there[4+(k ^ 1)] if there else 0
        if self.route == 'reverse':
            return reverse > 0
        if self.route == 'flip':
            return reverse > forward
        if self.route == 'open' and not (forward or reverse):
            return True
        return forward > reverse

    def tick(self, active, *, local_bias=None):
        incoming = self.pending.pop(0)
        outgoing = set()
        events = {}
        for site in active:
            if site not in incoming:
                drive = self.field.current(site, local_bias[site] if local_bias is not None else None)
                if not drive:
                    continue
                events[site] = drive
            for k in range(6):
                target = neighbour(site, k)
                if self.permits(site, k, target):
                    outgoing.add(target)
        self.pending.append(outgoing)
        return events

    def checkpoint(self):
        return dict(version=1, field=self.field.checkpoint(), route=self.route,
                    pending=[sorted(s) for s in self.pending])

    @classmethod
    def restore(cls, state):
        from mendel.branch_field import grow_relay
        if state['version'] != 1:
            raise ValueError('Unknown relay checkpoint')
        field = Field.restore(state['field'])
        result = grow_relay(dict(format='branch-relay-v1', field=field.card,
                                 route=state['route'], lag=len(state['pending'])), field.ports)
        result.field = field
        result.pending = [set(map(tuple, values)) for values in state['pending']]
        return result


class QuestionRelay:
    """One tick of locally expressed question at each currently active site."""
    def __init__(self, base, bias_route):
        self.base = base
        self.field = base.field
        self.bias_route = Relay(self.field, bias_route, 1)
        self.previous = {}

    def tick(self, active):
        bias = {}
        for site in active:
            incoming = set()
            for k in range(6):
                origin = neighbour(site, k)
                if origin in self.previous and self.bias_route.permits(origin, k ^ 1, site):
                    incoming.add(self.previous[origin])
            bias[site] = incoming.pop() if len(incoming) == 1 else self.field.question
        self.previous = bias
        return self.base.tick(bias.keys(), local_bias=bias)

    def checkpoint(self):
        return dict(version=1, base=self.base.checkpoint(), bias=self.bias_route.route,
                    previous=sorted(self.previous.items()))

    @classmethod
    def restore(cls, state):
        from mendel.branch_field import grow_question, question
        base = Relay.restore(state['base'])
        if state['version'] != 1 or base.route != 'valve' or len(base.pending) != 1:
            raise ValueError('Invalid question checkpoint')
        net = grow_question(question(state['bias']), base.field.ports)
        net.base = base
        net.field = net.bias_route.field = base.field
        for site, q in state['previous']:
            if (len(site) != 3 or any(type(x) is not int for x in site)
                    or len(q) != 4 or any(x not in (-1, 1) for x in q)):
                raise ValueError('Invalid local bias')
            net.previous[tuple(site)] = tuple(q)
        return net
