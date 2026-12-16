"""Finite developmental edits, independent of the school scores."""
from . import composition


def write(parent,width=(1,5),retention=.985,frame="none",order=0):
    return dict(format="design-school-v1", parent=parent, width=list(width),
                retention=retention, frame=frame, order=order)


def children(card,stage):
    if stage=="material":
        for w in ((1,1),(1,5),(5,5)):
            for r in (.985,1.):
                child=write(card["parent"],w,r)
                if child!=card:
                    yield child
    elif stage=="junction":
        for frame in ("fixed","surface"):
            for order in (0,1,2):
                yield dict(card,frame=frame,order=order)
    else:
        raise ValueError(stage)


def grow(card):
    if (type(card) is not dict or set(card)!=set(write(None))
            or card["format"]!="design-school-v1" or type(card["width"]) is not list
            or card["width"] not in ([1,1],[1,5],[5,5])
            or any(type(i) is not int for i in card["width"])
            or type(card["retention"]) is not float or card["retention"] not in (.985,1.)
            or type(card["order"]) is not int or card["order"] not in (0,1,2)
            or card["frame"] not in ("fixed","surface","none")
            or (card["frame"]=="none" and card["order"])):
        raise ValueError("Invalid design edit")
    board=composition.grow(card["parent"])
    board["seam"]["retention"]=card["retention"]
    board["design"]={k:v for k,v in card.items() if k!="parent"}
    return board
