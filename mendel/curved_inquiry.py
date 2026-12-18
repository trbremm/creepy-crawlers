"""Mendel card for a branching Cajal volume with locally dividing contacts."""
from . import cajal


def write(seed, cone=25, forks=31):
    if forks not in (31, 80) or cone not in (25, 50):
        raise ValueError("unapproved cone")
    return dict(format='curved-inquiry-v1', parent=cajal.branching(seed),
                cone=cone, forks=forks, yield_count=12, spread=.07, load=.09, step=1.,
                angle=.7, reach=.5, radius=.8, rebuild=128)


def reader(seed, mode):
    if mode not in ('pair', 'direct'):
        raise ValueError('unknown reader')
    return dict(write(seed, 25, 80), reader=mode)


def crossed(seed, mode='pair'):
    if mode not in ('pair','direct','single','shared','parallel'):
        raise ValueError('unknown crossing')
    return dict(reader(seed,'pair'), crossing=mode)


def sensitive(seed):
    return dict(crossed(seed), gland=dict(rate=.025, decay=.04, high=.24, low=.12, warm=24))


def grow(card):
    seed = card['parent']['seed']
    expected = (sensitive(seed) if 'gland' in card else
                crossed(seed, card['crossing']) if 'crossing' in card else
                reader(seed, card['reader']) if 'reader' in card
                else write(seed, card['cone'], card['forks']))
    if card != expected:
        raise ValueError('unknown developmental card')
    board = cajal.grow(card['parent'])
    cajal.say_back(board)
    del board['centres']
    return dict(board, growth=card)


def validate(board):
    if board != grow(board['growth']):
        raise ValueError('altered tree board')
