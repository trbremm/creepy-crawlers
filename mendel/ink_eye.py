"""Seebug paid-return pupil attached to Escher instead of an insect."""
from . import cajal, sketch, escher


def write(seed):
    return dict(format="ink-eye-v1",pen=sketch.outline(seed),
                decision=cajal.branching(seed),retention=.1,fee_scale=5,
                rate=.55,initial=.8,exploration=.18,contrast=12)


def focus(seed):
    return dict(write(seed),format="ink-focus-v1",fovea=escher.retina(seed))


def grow(g):
    writer=focus if g.get("format")=="ink-focus-v1" else write
    if cajal.canonical(g)!=cajal.canonical(writer(g["decision"]["seed"])):
        raise ValueError("unapproved ink eye")
    pupil=cajal.grow(g["decision"])
    pupil["gene"]=dict(pupil["gene"],initial_probe=g["initial"],initial_report=g["initial"],
                       probe_rate=g["rate"],verdict_rate=g["rate"],exploration=g["exploration"])
    pupil["retention"]=g["retention"]
    board=dict(gene=g,pupil=pupil,pen=sketch.grow(g["pen"]))
    if writer==focus:
        board["fovea"]=escher.grow(g["fovea"])
    return board
