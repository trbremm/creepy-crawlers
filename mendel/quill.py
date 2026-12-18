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
