"""Mendel grows a cylindrical sheet over the two edit axes."""
import math
from .guilds import validate


def write(explorer,shape):
    return dict(format="explorer-surface-v1",explorer=explorer,shape=list(shape),
                radius=.55,pitch=.4,dwell=.16,sensitivity=4.,compression=4.)


def grow(card):
    if (type(card) is not dict or card.get("shape") not in ([6,7],[5,4])
            or any(type(x) is not int for x in card["shape"])
            or card!=write(validate("explorer",card["explorer"]),card["shape"])):
        raise ValueError("Invalid explorer surface")
    h,w=card["shape"]
    r=card["radius"]
    xyz=[[r*math.cos(2*math.pi*j/w),r*math.sin(2*math.pi*j/w),i*card["pitch"]]
         for i in range(h) for j in range(w)]
    return dict(card,xyz=xyz)
