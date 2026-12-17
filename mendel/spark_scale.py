"""Add directional delay planes to the existing validated Spark descendant."""
import json
from . import partner_thump

DEPTHS = (4, 16, 64, 1024)


def write(depth):
    if type(depth) is not int or depth not in DEPTHS:
        raise ValueError("Invalid delay depth")
    return dict(format="spark-scale-v1", parent=partner_thump.write("spark"),
                delay=dict(depth=depth, prior=2, coupling=.45, threshold=.1,
                           ports=[["light",[6]],["accelerometer",[.2]*3],
                                  ["velocity",[.05]*2],["applied_roll",[.03]*2],
                                  ["gyroscope",[180]*3],["ir",[255]*4],["speed",[.05]]]))


def grow(card):
    gene=write(card["delay"]["depth"])
    if json.dumps(card,sort_keys=True,allow_nan=False)!=json.dumps(gene,sort_keys=True):
        raise ValueError("Unknown delay anatomy")
    board=partner_thump.grow(gene["parent"])
    # The same distributed skin ordering as the whole body. Signed pairs
    # feed separate contacts. No cue, target or delay is selected here.
    n=sum(len(scales) for _,scales in gene["delay"]["ports"])*2
    board["delay"]=dict(gene["delay"],width=n,sites=[(37*i+3)%len(board["bonds"]) for i in range(n)])
    return board
