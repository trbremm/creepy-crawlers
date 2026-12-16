"""Equal-capacity descendants of the oriented fine founder."""
from . import oriented


def edit(parent, frequency=5, window=6):
    return dict(parent=parent, frequency=frequency, window=window)


def grow(card):
    if (type(card) is not dict or set(card) != set(edit(None))
            or type(card["frequency"]) is not int or card["frequency"] not in range(1,6)
            or type(card["window"]) is not int or card["window"] not in (2,3,4,6)
            or card["parent"].get("frequency") != 5):
        raise ValueError("Invalid receptive edit")
    board = oriented.grow(card["parent"])
    board["seam"].update(frequency=card["frequency"], window=card["window"])
    return board


def material(card):
    return [edit(card["parent"], f) for f in range(1,5)]


def structure(card):
    return [edit(card["parent"], card["frequency"], w) for w in (2,3,4)]


def grid(card):
    return [edit(card["parent"], f,w) for f in range(1,6) for w in (6,2,3,4)
            if (f,w) != (5,6)]
