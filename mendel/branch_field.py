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
