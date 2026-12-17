"""Plastic afferent traces and contact inhibition in a sparse cubic volume."""
from mendel.branch_field import validate

STEPS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def neighbour(site, k):
    x, y, z = site
    a, b, c = STEPS[k]
    return x+a, y+b, z+c


class Flow:
    """Conservative tracer transport on the six faces of occupied voxels.

    Drift follows net traversal counts. Diffusion uses equal face fractions.
    A closed face retains its share. Uptake follows transport each tick.
    """
    def __init__(self, tissue, spec):
        self.tissue = tissue
        self.spec = spec.copy()
        self.mobile = {}

    def release(self, point, species, amount=1.):
        if (point not in self.tissue or type(species) is not int or species < 0
                or type(amount) not in (int, float) or not 0 < amount < float('inf')):
            raise ValueError('Invalid tracer release')
        key = point, species
        self.mobile[key] = self.mobile.get(key, 0.) + amount

    def stencil(self, point):
        drift = self.spec['drift']
        diffuse = self.spec['diffusion'] / 6
        edges = []
        for k, count in enumerate(self.tissue[point][4:]):
            target = neighbour(point, k)
            other = self.tissue.get(target)
            if other is not None:
                net = count - other[4+(k ^ 1)]
                edges.append((target, max(0, net if drift > 0 else -net)))
        total = sum(w for _, w in edges)
        for target, weight in edges:
            fraction = diffuse + (abs(drift) * weight / total if total else 0.)
            if fraction:
                yield target, fraction
        stay = 1 - len(edges)*diffuse - (abs(drift) if total else 0.)
        if stay > 0:
            yield point, stay

    def tick(self):
        arrivals = {}
        for (point, species), amount in sorted(self.mobile.items()):
            for target, fraction in self.stencil(point):
                key = target, species
                arrivals[key] = arrivals.get(key, 0.) + amount * fraction
        bound = {}
        self.mobile = {}
        for key, amount in arrivals.items():
            uptake = amount * self.spec['uptake']
            if uptake:
                bound[key] = uptake
            if amount > uptake:
                self.mobile[key] = amount - uptake
        return bound

    def checkpoint(self):
        return [[p, species, mass] for (p, species), mass in sorted(self.mobile.items())]


class Field:
    def __init__(self, card, ports):
        self.card = validate(card)
        self.ports = tuple(map(tuple, ports))
        if (len(set(self.ports)) != 4 or
                any(len(p) != 3 or any(type(x) is not int for x in p) for p in self.ports)):
            raise ValueError('Expected four distinct lattice contacts')
        self.tissue = {}
        self.question = None
        self.flow = Flow(self.tissue, self.card['flow']) if 'flow' in self.card else None

    def enable_flow(self, spec):
        if self.flow is not None:
            raise ValueError('Flow already present')
        self.card = validate(dict(self.card, flow=spec))
        self.flow = Flow(self.tissue, self.card['flow'])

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
        state = dict(version=1, card=validate(self.card), ports=self.ports,
                     tissue=[[p, v.copy()] for p, v in self.tissue.items()])
        if self.flow:
            state['mobile'] = self.flow.checkpoint()
        return state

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
        if ('mobile' in state) != bool(tissue.flow):
            raise ValueError('Missing or unexpected flow state')
        for p, species, mass in state.get('mobile', ()):
            if (tuple(p), species) in tissue.flow.mobile:
                raise ValueError('Duplicate tracer')
            tissue.flow.release(tuple(p), species, mass)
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

    def propagate(self, active):
        bias = {}
        for site in active:
            incoming = set()
            for k in range(6):
                origin = neighbour(site, k)
                if origin in self.previous and self.bias_route.permits(origin, k ^ 1, site):
                    incoming.add(self.previous[origin])
            bias[site] = incoming.pop() if len(incoming) == 1 else self.field.question
        self.previous = bias
        return bias

    def tick(self, active):
        bias = self.propagate(active)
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


class PriorityField:
    """Two competing input synapses per background at each excitable site."""
    def __init__(self, card, trace):
        self.card = card
        self.trace = trace
        self.field = trace.field
        self.weights = {}
        self.tags = {}
        self.background = 0
        self.medium = Relay(self.field, card['medium'], 1) if 'medium' in card else None

    def deposit(self, site, channel):
        """One release into the medium. Unabsorbed material washes out."""
        if self.field.flow:
            self.field.flow.release(site, 2*self.background + channel)
            return
        route = self.medium.route

        def mark(point, dose):
            tag = self.tags.setdefault((point, self.background), [0., 0.])
            tag[channel] += dose

        mark(site, 1. if route == 'local' else .5)
        if route in ('local', 'half'):
            return
        receivers = []
        for k in range(6):
            target = neighbour(site, k)
            if target in self.field.tissue and self.medium.permits(site, k, target):
                receivers.append(target)
        for target in receivers:
            mark(target, .5 / len(receivers))

    def sense(self, background):
        if type(background) is not int or background not in (0, 1):
            raise ValueError('Expected a binary background')
        self.background = background

    def tick(self, active):
        for key, tag in self.tags.items():
            tag[0] *= self.card['decay']
            tag[1] *= self.card['decay']
        if self.field.flow:
            for (p, species), dose in self.field.flow.tick().items():
                bg, channel = divmod(species, 2)
                if bg < 2:
                    self.tags.setdefault((p, bg), [0., 0.])[channel] += dose
        inherited = self.trace.propagate(active)
        local = {}
        competing = {}
        now = self.field.question
        for site, old in inherited.items():
            local[site] = now
            if old == now:
                continue
            key = (site, self.background)
            w = self.weights.get(key, (0., 0.))
            # The stronger synapse gates expression only. The original trace
            # continues downstream even when this site prefers the broadcast.
            local[site] = old if w[0] > w[1] else now
            competing[site] = (self.field.current(site, old), self.field.current(site, now))
        if self.medium or self.field.flow:
            blocked = self.trace.base.pending[0]
            for site, currents in competing.items():
                # Only a freely selected silence with a viable alternative.
                chosen = int(local[site] == now)
                if site not in blocked and not currents[chosen] and currents[1-chosen]:
                    self.deposit(site, chosen)
        events = self.trace.base.tick(local, local_bias=local)
        for site, output in events.items():
            if site in competing:
                key = (site, self.background)
                tag = self.tags.setdefault(key, [0., 0.])
                for i, current in enumerate(competing[site]):
                    tag[i] += current * output
        return events

    def consequence(self, pulse):
        """One ambient modulator. No access to the question, target or inlet."""
        if pulse not in (-1, 0, 1):
            raise ValueError('Invalid consequence')
        if pulse:
            for key, tag in self.tags.items():
                w = self.weights.setdefault(key, [0., 0.])
                for i in range(2):
                    w[i] = self.card['retention'] * w[i] + pulse * tag[i]
        self.tags.clear()

    def checkpoint(self):
        def dump(values):
            return [[p, b, v.copy()] for (p, b), v in sorted(values.items())]
        card = self.card.copy()
        if 'flow' in card:
            card['flow'] = card['flow'].copy()
        return dict(version=1, card=card, trace=self.trace.checkpoint(),
                    background=self.background, weights=dump(self.weights), tags=dump(self.tags))

    @classmethod
    def restore(cls, state):
        from math import isfinite
        from mendel.branch_field import grow_priority
        trace = QuestionRelay.restore(state['trace'])
        if state['version'] != 1 or trace.bias_route.route != 'valve':
            raise ValueError('Invalid priority checkpoint')
        net = grow_priority(state['card'], trace.field.ports)
        if trace.field.card.get('flow') != net.card.get('flow'):
            raise ValueError('Inconsistent flow genome')
        net.trace, net.field = trace, trace.field
        if net.medium:
            net.medium.field = trace.field
        net.sense(state['background'])
        for name in ('weights', 'tags'):
            values = getattr(net, name)
            for p, b, w in state[name]:
                key = (tuple(p), b)
                if (tuple(p) not in net.field.tissue or b not in (0, 1) or key in values
                        or len(w) != 2 or any(type(v) is not float or not isfinite(v) for v in w)):
                    raise ValueError('Invalid local trace')
                values[key] = w.copy()
        return net


class Circulation:
    """Excitable tissue with activity-grown conductances and local inhibition."""
    def __init__(self, card, phases):
        self.card = card
        self.phase = dict(phases)
        if not self.phase or any(len(p) != 3 or any(type(x) is not int for x in p)
                                 or type(v) is not int or v not in range(4)
                                 for p,v in self.phase.items()):
            raise ValueError('Invalid excitable tissue')
        self.contacts = {p: [(k, neighbour(p,k)) for k in range(6)
                             if neighbour(p,k) in self.phase] for p in self.phase}
        # Same six outgoing face slots as a developed branch field.
        self.tissue = {p: [0.]*10 for p in self.phase}
        self.flow = Flow(self.tissue, card['flow'])

    def tick(self, *, sense=True, plastic=True):
        firing = {p for p,v in self.phase.items() if v == 3}
        for p in sorted(firing):
            self.flow.release(p, 0)
        bound = self.flow.tick()
        following = {}
        for p, phase in self.phase.items():
            if phase:
                following[p] = phase-1
            else:
                inhibited = sense and bound.get((p,0), 0.) >= self.card['threshold']
                drive = sum(q in firing for _,q in self.contacts[p])
                following[p] = 3 if drive >= 1 + inhibited else 0
        if plastic:
            for p, edges in self.contacts.items():
                for k, q in edges:
                    strength = self.tissue[p][4+k]
                    self.tissue[p][4+k] = (strength * self.card['retention']
                                            + int(p in firing and following[q] == 3))
        self.phase = following
        return bound

    def checkpoint(self):
        return dict(card=dict(self.card, flow=self.card['flow'].copy()),
                    cells=[[p,v,self.tissue[p][4:]] for p,v in sorted(self.phase.items())],
                    mobile=self.flow.checkpoint())

    @classmethod
    def restore(cls, state):
        from mendel.branch_field import grow_circulation
        cells = state['cells']
        net = grow_circulation(state['card'], [(tuple(p),v) for p,v,_ in cells])
        if len(cells) != len(net.phase):
            raise ValueError('Repeated voxel')
        for p,_,weights in cells:
            if len(weights) != 6 or any(type(w) is not float or not 0 <= w < float('inf')
                                        for w in weights):
                raise ValueError('Invalid conductance')
            net.tissue[tuple(p)][4:] = weights.copy()
        for p,s,dose in state['mobile']:
            if (tuple(p),s) in net.flow.mobile:
                raise ValueError('Repeated tracer')
            net.flow.release(tuple(p),s,dose)
        return net
