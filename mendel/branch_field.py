"""Mendel grammar for an experimental four-afferent branch sheet in 3D."""


def write():
    return dict(format='branch-field-v1', threshold=4, clearance=3, reach=16)


def validate(card):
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


def contrast():
    return dict(priority(), format='branch-contrast-v1')


def grow_priority(card, ports):
    from volumes.branch_field import PriorityField, ContrastField
    if (type(card) is not dict or set(card) != set(priority()) or
            card['format'] not in (priority()['format'], contrast()['format']) or
            any(type(card[k]) is not float or not 0 < card[k] < 1
                for k in ('retention', 'decay'))):
        raise ValueError('Invalid priority genome')
    cls = ContrastField if card['format'] == contrast()['format'] else PriorityField
    return cls(card.copy(), grow_question(question(), ports))

def association():
    return dict(format='branch-association-v1', field=write(), retention=.9, prior=2.)


def grow_association(card, ports):
    from volumes.branch_field import AssociationField
    if (type(card) is not dict or set(card) != set(association()) or
            card['format'] != association()['format'] or
            type(card['retention']) is not float or not 0 < card['retention'] <= 1 or
            type(card['prior']) is not float or not 0 < card['prior'] <= 32):
        raise ValueError('Invalid association genome')
    field = grow(card['field'],ports)
    return AssociationField(dict(card,field=field.card.copy()),field)


def resonance(rounds=2):
    return dict(association(), format='branch-resonance-v1', rounds=rounds)


def grow_resonance(card, ports):
    from volumes.branch_field import ResonanceField
    if (type(card) is not dict or set(card) != set(resonance()) or
            card['format'] != resonance()['format'] or
            type(card['rounds']) is not int or not 1 <= card['rounds'] <= 8):
        raise ValueError('Invalid resonance genome')
    base = dict(card, format=association()['format'])
    del base['rounds']
    field = grow_association(base, ports).field
    return ResonanceField(dict(card,field=field.card.copy()),field)
