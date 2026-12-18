"""Two complete Compass copies and a common middle plane."""
from . import value


def write():
    return dict(format='compass-pair-1',body=value.write('bolt-compass'),
                orientation=[1,-1],rate=.32,retention=.85,ports=[0,4,12,20,24])


def grow(card):
    if card==cord():
        base=grow(card['parent'])
        return dict(base,cord={k:v for k,v in card.items() if k!='parent'})
    if card!=write():
        raise ValueError('Invalid hemisphere card')
    board=value.grow(card['body'])
    return dict(body=board,orientation=card['orientation'],rate=card['rate'],
                retention=card['retention'],
                ports=card['ports'],bridge=dict(board['ink']['tissue'],substeps=4))


def cord():
    return dict(format='compass-cord-1',parent=write(),return_gain=.12,learn=.24,
                contacts=[[1.2]*3+[.8]*3,[.8]*3+[1.2]*3],
                choice=[0,12,24],motor=[0,24],sense=[0,4,10,14,20,24])
