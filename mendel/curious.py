"""Bounded intrinsic drive and a receptor with no goal port."""
from . import frankenbolt as dna
import json


def write():
    return json.loads((dna.FOLDER/'curious-t1.json').read_bytes())


def grow(card):
    if set(card)!={'format','founder','exploration','ambient_light'} or card['format']!='frankenbolt-curious-v1':
        raise ValueError('invalid curious dialect')
    ranges={'exploration':{'habituation':(0,6),'renewal_s':(.5,10)},'ambient_light':{'coupling':(0,1)}}
    for group,rules in ranges.items():
        if card[group].keys()!=rules.keys():
            raise ValueError('unknown developmental word')
        for k,(lo,hi) in rules.items():
            v=card[group][k]
            if type(v) not in (int,float) or not lo<=v<=hi:
                raise ValueError(k)
    board=dna.grow(card['founder'])
    board['body'].update(need='explore unfamiliar motion', exploration=card['exploration'].copy(),
                         ambient_light=card['ambient_light'].copy())
    if say_back(board)!=card:
        raise ValueError('readback mismatch')
    return board


def say_back(board):
    return dict(format='frankenbolt-curious-v1',founder=dna.say_back(board),
                exploration=board['body']['exploration'],ambient_light=board['body']['ambient_light'])

