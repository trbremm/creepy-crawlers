"""One fixed growth experiment. Access is specified before the trials."""
import json
from . import chronos, fusion


def write():
    return dict(format="embryo-1", parent=chronos.write(), rate=.1,
                surface=dict(depth=8, reg=.00001, fraction=.55, layers=[1,2]))


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False)!=json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid growth genome")
    chronos.grow(card['parent'])
    stages=fusion.grow(card['parent']['parent'])
    sites=[25*z+k for z in card['surface']['layers'] for k in stages[0]['inputs']]
    return dict(stages=stages,sites=sites)
