"""Mendel grammar for an experimental four-afferent branch sheet in 3D."""


def write():
    return dict(format='branch-field-v1', threshold=4, clearance=3, reach=16)


def flow(drift=.75, diffusion=.0, uptake=.125):
    return dict(drift=drift, diffusion=diffusion, uptake=uptake)


def validate_flow(spec):
    if (type(spec) is not dict or set(spec) != set(flow()) or
            any(type(v) not in (int, float) or not -1 <= v <= 1 for v in spec.values()) or
            spec['uptake'] < 0 or spec['diffusion'] < 0 or
            abs(spec['drift']) + spec['diffusion'] > 1):
        raise ValueError('Invalid flow fractions')
    return spec.copy()


def validate(card):
    if type(card) is dict and 'flow' in card:
        base = card.copy()
        spec = validate_flow(base.pop('flow'))
        return dict(validate(base), flow=spec)
    if (type(card) is not dict or set(card) != set(write()) or
            card['format'] != 'branch-field-v1' or
            any(type(card[k]) is not int or not 1 <= card[k] <= 16
                for k in ('threshold', 'clearance', 'reach'))):
        raise ValueError('Invalid branch field genome')
    return card.copy()


def grow(card, ports):
    from volumes.branch_field import Field
    return Field(validate(card), ports)


def relay(route='forward', lag=1):
    return dict(format='branch-relay-v1', field=write(), route=route, lag=lag)


def grow_relay(card, ports):
    from volumes.branch_field import Relay
    routes = ('forward', 'all', 'reverse', 'valve', 'flip', 'open')
    if (type(card) is not dict or set(card) != set(relay()) or
            card['format'] != 'branch-relay-v1' or card['route'] not in routes
            or type(card['lag']) is not int or card['lag'] not in (1, 2)):
        raise ValueError('Invalid relay genome')
    return Relay(grow(card['field'], ports), card['route'], card['lag'])


def question(bias='valve'):
    return dict(format='branch-question-v1', bias=bias)


def grow_question(card, ports):
    from volumes.branch_field import QuestionRelay
    if (type(card) is not dict or set(card) != set(question()) or
            card['format'] != 'branch-question-v1' or
            card['bias'] not in ('valve', 'all', 'flip', 'forward')):
        raise ValueError('Invalid question genome')
    return QuestionRelay(grow_relay(relay('valve'), ports), card['bias'])


def priority():
    return dict(format='branch-priority-v1', retention=0.75, decay=0.99)


def medium(route='local'):
    return dict(priority(), format='branch-medium-v1', medium=route)


def flowing(**options):
    return dict(priority(), format='branch-flow-v1', flow=flow(**options))


def grow_priority(card, ports):
    if type(card) is dict and 'flow' in card:
        if set(card) != set(flowing()) or card.get('format') != 'branch-flow-v1':
            raise ValueError('Invalid flow genome')
        base = card.copy()
        spec = validate_flow(base.pop('flow'))
        base['format'] = priority()['format']
        net = grow_priority(base, ports)
        net.field.enable_flow(spec)
        net.card = dict(card, flow=spec)
        return net
    from volumes.branch_field import PriorityField
    spec = medium() if type(card) is dict and 'medium' in card else priority()
    if (type(card) is not dict or set(card) != set(spec) or
            card['format'] != spec['format'] or
            card.get('medium', 'local') not in ('local', 'half', 'valve', 'flip', 'all') or
            any(type(card[k]) is not float or not 0 < card[k] < 1
                for k in ('retention', 'decay'))):
        raise ValueError('Invalid priority genome')
    return PriorityField(card.copy(), grow_question(question(), ports))

def circulation(drift=1., uptake=.125, threshold=.075, retention=.9):
    return dict(format='circulation-v1', flow=flow(drift, 0., uptake),
                threshold=threshold, retention=retention)


def grow_circulation(card, phases):
    from volumes.branch_field import Circulation
    if (type(card) is not dict or set(card) != set(circulation()) or
            card['format'] != 'circulation-v1' or
            type(card['retention']) is not float or not 0 <= card['retention'] <= 1 or
            type(card['threshold']) is not float or not 0 < card['threshold'] < float('inf')):
        raise ValueError('Invalid circulation genome')
    return Circulation(dict(card, flow=validate_flow(card['flow'])), phases)
