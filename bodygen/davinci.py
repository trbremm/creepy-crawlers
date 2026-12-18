"""DaVinci's static composition adapter for Argiope.

Port BodyGen.placeRing (docs/bodygen/grow.js) and DaVinci.shell's
body-relative plate positions (docs/bodygen/davinci.js at eb9109c6).
The page owns the behaviour. These are drawing coordinates only.
"""
from math import cos, sin, tau


def ring(count, x, y, rx, ry):
    return [[round(x+rx*cos(tau*i/count), 3), round(y+ry*sin(tau*i/count), 3)]
            for i in range(count)]


def plan(study):
    brief = study["graphics"]
    action = brief["relation"]
    initial = study["initial"]
    # A card has two local frames. Keep the same subject when a relation changes.
    frames = {
        "approach": [(65, 68, 1.02, -14), (186, 40, .90, 0)],
        "compare": [(61, 63, .93, 0), (179, 63, .93, 0)],
        "exchange": [(58, 60, .90, 0), (182, 60, .90, 0)],
        "connect": [(55, 62, .91, 0), (185, 62, .91, 0)],
        "orbit": [(120, 60, .71, 0), (0, 0, .19, 0)],
        "orient": [(120, 60, .86, 0), (0, 0, .53, 0)],
    }
    left, right = frames[action]
    pieces = []
    def place(form, pose):
        x,y,size,angle = pose
        # Reserve space for the actual extent of each pen, including feelers.
        extent = {"fly":57,"bug":65,"web":57,"lamp":37,"fish":56,
                  "shell":56,"hopper":56,"octopus":58,"spider":44}.get(form,46)
        size = min(size, round(min(x,240-x,y,120-y)/extent*.94, 3))
        piece = dict(form=form, at=[x,y], scale=size, angle=angle)
        if form=="shell":
            # Centres of seven equally spaced plates in the local body frame.
            piece["plates"] = [round(41*.805*i/3, 3) for i in range(-3,4)]
        pieces.append(piece)
    place(brief["subject"],left)
    if action=="orbit":
        count = initial.get("cells",8)
        for x,y in ring(count,120,60,88,44):
            place(brief["partner"],(x,y,*right[2:]))
    elif action=="orient":
        angle = initial.get("dial",0)
        a = tau*angle/360
        place(brief["partner"],(round(120+84*cos(a),3),round(60+38*sin(a),3),*right[2:]))
    else:
        place(brief["partner"],right)
    return dict(relation=action,pieces=pieces,delay=action=="orbit" and initial.get("slow",False))


def guide(plan):
    """The composition owns the path. It never specifies the dash lengths."""
    return {
        "compare": ("divider", "M120 15q-2 42 0 90"),
        "approach": ("trail", "M8 96Q36 100 58 79T160 44"),
    }[plan["relation"]]
