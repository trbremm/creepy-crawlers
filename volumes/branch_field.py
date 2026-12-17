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

    width = 2

    def choose_original(self, key):
        a,b = self.weights.get(key, (0.,0.))
        return a > b

    def coordinates(self, a, b):
        return a,b

    def sense(self, background):
        if type(background) is not int or background not in (0, 1):
            raise ValueError('Expected a binary background')
        self.background = background

    def tick(self, active):
        for tag in self.tags.values():
            for i in range(self.width):
                tag[i] *= self.card['decay']
        inherited = self.trace.propagate(active)
        local = {}
        competing = {}
        now = self.field.question
        for site, old in inherited.items():
            local[site] = now
            if old == now:
                continue
            key = (site, self.background)
            # The stronger synapse gates expression only. The original trace
            # continues downstream even when this site prefers the broadcast.
            local[site] = old if self.choose_original(key) else now
            competing[site] = self.coordinates(self.field.current(site, old),
                                                self.field.current(site, now))
        events = self.trace.base.tick(local, local_bias=local)
        for site, output in events.items():
            if site in competing:
                key = (site, self.background)
                tag = self.tags.setdefault(key, [0.] * self.width)
                for i, current in enumerate(competing[site]):
                    tag[i] += current * output
        return events

    def consequence(self, pulse):
        """One ambient modulator. No access to the question, target or inlet."""
        if pulse not in (-1, 0, 1):
            raise ValueError('Invalid consequence')
        if pulse:
            for key, tag in self.tags.items():
                w = self.weights.setdefault(key, [0.] * self.width)
                for i in range(self.width):
                    w[i] = self.card['retention'] * w[i] + pulse * tag[i]
        self.tags.clear()

    def checkpoint(self):
        def dump(values):
            return [[p, b, v.copy()] for (p, b), v in sorted(values.items())]
        return dict(version=1, card=self.card.copy(), trace=self.trace.checkpoint(),
                    background=self.background, weights=dump(self.weights), tags=dump(self.tags))

    @classmethod
    def restore(cls, state):
        from math import isfinite
        from mendel.branch_field import grow_priority
        trace = QuestionRelay.restore(state['trace'])
        if state['version'] != 1 or trace.bias_route.route != 'valve':
            raise ValueError('Invalid priority checkpoint')
        net = grow_priority(state['card'], trace.field.ports)
        net.trace, net.field = trace, trace.field
        net.sense(state['background'])
        for name in ('weights', 'tags'):
            values = getattr(net, name)
            for p, b, w in state[name]:
                key = (tuple(p), b)
                if (tuple(p) not in net.field.tissue or b not in (0, 1) or key in values
                        or len(w) != net.width or any(type(v) is not float or not isfinite(v) for v in w)):
                    raise ValueError('Invalid local trace')
                values[key] = w.copy()
        return net


class ContrastField(PriorityField):
    """One signed difference per site and context. Presence retains update timing."""
    width = 1

    def choose_original(self, key):
        return self.weights.get(key, (0.,))[0] > 0

    def coordinates(self, a, b):
        return (a-b,)


class AssociationField:
    """Compete on local predictive consistency at developed contact sites."""
    def __init__(self, card, field):
        self.card = card
        self.field = field
        self.contacts = {}
        self.memory = {}
        self.pending = None

    def mature(self):
        if self.memory or self.pending is not None:
            raise RuntimeError('Cannot change contact addresses during learning')
        self.contacts = {}
        for site, cell in sorted(self.field.tissue.items()):
            if any(sum(abs(a-b) for a,b in zip(site,p)) < self.field.card['clearance']
                   for p in self.field.ports):
                continue
            local = tuple(i for i,n in enumerate(cell[:4]) if n >= self.field.card['threshold'])
            if local:
                self.contacts[site] = local
        if not self.contacts:
            raise ValueError('No developed contacts')

    def respond(self, signs):
        if not self.contacts or self.pending is not None:
            raise RuntimeError('Mature tissue and settle the previous outcome first')
        if len(signs) != 4 or any(s not in (-1,1) for s in signs):
            raise ValueError('Expected four polarities')
        best = -1.
        active = []
        for p, channels in self.contacts.items():
            key = p, tuple(signs[i] for i in channels)
            active.append(key)
            support, count = self.memory.get(key,(0.,0.))
            strength = abs(support)/(self.card['prior']+count)
            if strength > best:
                best = strength
                winner = key
                reply = 1 if support >= 0 else -1
        self.pending = active, reply
        return reply, winner, best

    def consequence(self, pulse):
        if self.pending is None or pulse not in (-1,0,1):
            raise ValueError('Expected a pending reply and signed outcome')
        active, reply = self.pending
        if pulse:
            keep = self.card['retention']
            for key in active:
                support, count = self.memory.get(key,(0.,0.))
                self.memory[key] = (keep*support + pulse*reply, keep*count + 1.)
        self.pending = None

    def checkpoint(self):
        if self.pending is not None:
            raise RuntimeError('Checkpoint between outcomes')
        return dict(card=dict(self.card,field=self.card['field'].copy()),
                    field=self.field.checkpoint(),
                    memory=[[p,x,s,n] for (p,x),(s,n) in sorted(self.memory.items())])

    @classmethod
    def restore(cls, state):
        from mendel.branch_field import grow_association
        field = Field.restore(state['field'])
        net = grow_association(state['card'],field.ports)
        if net.field.card != field.card:
            raise ValueError('Different tissue')
        net.field = field
        net.mature()
        for p,x,s,n in state['memory']:
            key = tuple(p),tuple(x)
            if (key in net.memory or key[0] not in net.contacts or
                    len(x) != len(net.contacts[key[0]]) or any(v not in (-1,1) for v in x)
                    or type(s) is not float or type(n) is not float
                    or not 0 < n < float('inf') or not abs(s) <= n):
                raise ValueError('Invalid association')
            net.memory[key] = s,n
        return net


class ResonanceField(AssociationField):
    """Single-contact probes. Infer missing answers from signed common evidence."""
    def _key(self, site, question):
        if site not in self.contacts or type(question) is not int or question < 0:
            raise ValueError('Unknown site or question')
        return site, question

    def infer(self, question):
        profiles = {}
        direct = {}
        for (site,q),(s,n) in sorted(self.memory.items()):
            value = s/(n+self.card['prior'])
            if q == question:
                direct[site] = value
            else:
                profiles.setdefault(site,{})[q] = value
        # Each pair compares only shared indices. Neither distances nor
        # an experimenter's partner assignments enter the comparison.
        links = {}
        for p,a in profiles.items():
            links[p] = {}
            for r,b in profiles.items():
                if p == r:
                    continue
                common = sorted(a.keys() & b.keys())
                if common:
                    links[p][r] = sum(a[k]*b[k] for k in common)/len(common)
        signal = direct.copy()
        for _ in range(self.card['rounds']):
            next_signal = direct.copy()
            for p,edges in links.items():
                if p not in direct and edges:
                    next_signal[p] = sum(w*signal.get(r,0.) for r,w in edges.items())/len(edges)
            signal = next_signal
        return signal

    def respond(self, site, question):
        if self.pending is not None:
            raise RuntimeError('Unsettled reply')
        key = self._key(site,question)
        value = self.infer(question).get(site,0.)
        answer = 1 if value >= 0 else -1
        self.pending = [key],answer
        return answer,value

    @classmethod
    def restore(cls, state):
        from mendel.branch_field import grow_resonance
        field = Field.restore(state['field'])
        net = grow_resonance(state['card'],field.ports)
        if net.field.card != field.card:
            raise ValueError('Different tissue')
        net.field = field
        net.mature()
        for p,q,s,n in state['memory']:
            key = net._key(tuple(p),q)
            if (key in net.memory or type(s) is not float or type(n) is not float
                    or not 0 < n < float('inf') or not abs(s) <= n):
                raise ValueError('Invalid response profile')
            net.memory[key] = s,n
        return net
