"""An addressable memory for the utility of a fresh measurement."""
import json
from . import inquiry


def write(body="fusion"):
    if body=="bolt-live":
        return dict(write("bolt"),body=body,budget=None)
    if body not in ("fusion","bolt","long"):
        raise ValueError("Unknown body")
    return dict(format="question-1",parent=inquiry.write(),body=body,
                bins=([64,160,360,900] if body=="long" else [64,160,360]) if body!="bolt" else [7,13,22],
                budget=3 if body=="bolt" else 4,cost=.14,unknown=.32)


def grow(card):
    if json.dumps(card,sort_keys=True,allow_nan=False)!=json.dumps(write(card["body"]),sort_keys=True):
        raise ValueError("Invalid question genome")
    board=inquiry.grow(card['parent'])
    if card['body']=='bolt-live':
        board=grow(write("bolt"))
        board["value"]=card
        board["body"].update(speed=255/200,last=None,gap=None)
        return board
    if card['body']=='bolt':
        return dict(leaf=board['leaf'],value=card,body=dict(
            rest=.018,response=.035,speed=.10,width=.19,listen=.60,
            start=.55,last=3.95,gap=.26,quiet=3))
    return dict(board,value=card)
