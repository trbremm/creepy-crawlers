"""Develop the same fork on either side of the present."""
from . import tree_t1


def write(parent):
    return dict(format="t1-fractal-v1", parent=parent, depth=3, span=8,
                turn_degrees=45, shrink=.5, join="root-pair", directions=[-1,1])


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(card[k]) is not int for k in ("depth","span","turn_degrees"))
            or any(type(d) is not int for d in card["directions"])):
        raise ValueError("Invalid fractal recipe")
    board=tree_t1.grow(card["parent"])
    spec=board["fractal"]={k:v for k,v in card.items() if k!="parent"}
    if 1+spec["depth"]*spec["span"]!=board["rollout"]["steps"]:
        raise ValueError("Mismatched horizon")

    def fork(level,side):
        turn=0 if not level else side*spec["turn_degrees"]*spec["shrink"]**(level-1)
        children=[] if level==spec["depth"] else [fork(level+1,s) for s in (-1,1)]
        return dict(turn=turn,children=children)

    spec["root"]=fork(0,0)
    return board
