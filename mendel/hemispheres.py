"""Two complete Compass copies and a common middle plane."""
from . import value


def write():
    return dict(format='compass-pair-1',body=value.write('bolt-compass'),
                orientation=[1,-1],rate=.32,retention=.85,ports=[0,4,12,20,24])


def grow(card):
    if card!=write():
        raise ValueError('Invalid hemisphere card')
    board=value.grow(card['body'])
    return dict(body=board,orientation=card['orientation'],rate=card['rate'],
                retention=card['retention'],
                ports=card['ports'],bridge=dict(board['ink']['tissue'],substeps=4))
