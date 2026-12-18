"""Frozen Ink Critters wiring. Only this tested morphology may ship."""
import json

PORTS = dict(seek=.105, flee=.5, avoid=.39, warm=.34, trail=.20,
             listen=.155, feel=.14, curious=.185, detour=.315, pace=.365, back=.46)


def genome():
    return dict(version=1, seed=1, ports=PORTS.copy(), feedback=.18)


def emit(card):
    payload = json.dumps(card, allow_nan=False, sort_keys=True)
    if payload != json.dumps(genome(), sort_keys=True):
        raise ValueError("Unvalidated Quill wiring")
    return "window.QUILL_GENOME = " + payload + ";\n"


def school():
    return dict(format="quill-school-v1", parent=genome(),
                contact=dict(delay=6, rate=.45, threshold=.2, depth=.99))


def develop(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(school(), sort_keys=True):
        raise ValueError("Invalid school card")
    return school()


def endocrine():
    from .aster_glands import write
    caps = dict(write()["caps"], fraction=16/144)
    return dict(format="quill-glands-v1", parent=school(), caps=caps,
                strips=[["seek", 2, 1], ["trail", 0, 1], ["warm", -2, -1]])


def develop_endocrine(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(endocrine(), sort_keys=True):
        raise ValueError("Invalid Quill gland placement")
    return endocrine()


def anticipation():
    return dict(format="quill-anticipation-v1", parent=endocrine(),
                trace=dict(scale=24, rate=.8))


def validate_anticipation(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(anticipation(), sort_keys=True):
        raise ValueError("Invalid anticipatory wiring")
    return anticipation()


def fork(field=1, delayed=True):
    if type(field) is not int or field not in (1, 2, 3):
        raise ValueError("Invalid field seed")
    if type(delayed) is not bool:
        raise ValueError("Invalid credit mode")
    return dict(delayed=delayed, format="quill-fork-v1", parent=anticipation(), field=field,
                explore=.32, retention=.98, rate=.035)


def grow_fork(card):
    checked = fork(card["field"], card["delayed"])
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(checked, sort_keys=True):
        raise ValueError("Invalid fork contacts")
    return checked
