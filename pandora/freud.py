"""Project Freud. Observe one Pandora run without retaining a chat history."""
from contextlib import contextmanager
from contextvars import ContextVar


observer = ContextVar("pandora_freud", default=None)


@contextmanager
def monitor():
    """Collect completed Reviewer and volume steps in this execution context."""
    events = []
    token = observer.set(events)
    try:
        yield events
    finally:
        observer.reset(token)


def inspect_check(entries, bits):
    from .levels import levels
    with monitor() as events:
        data = levels(entries, "check", bits)
    return dict(bits=bits, replay=data["replay"], volume=data["volume"], events=events)


def describe(data):
    lines = ["Freud | check " + data["bits"] + " (claim, trace, noise)",
             "Reviewer reads and recorded logits | live volume delta = claim - trace"]
    volumes = {e["reader"]: e for e in data["events"] if e["stage"] == "volume"}
    for event in data["events"]:
        if event["stage"] != "reviewer":
            continue
        key, state = event["reader"], event["state"]
        scores = ", ".join(f"{n:+.3f}" for n in event["logits"]) or "exact"
        line = f"{key:9} {state['u']}{state['v']} ({scores}) -> {event['action']}"
        if key in volumes:
            step = volumes[key]
            delta = step["slots"].get("root/delta", "unavailable")
            line += f" | delta {delta} -> {step['action']}"
        else:
            line += " | volume unavailable"
        lines.append(line)
    ref = volumes.get("reference")
    if ref:
        for key, step in volumes.items():
            if (step["action"] == ref["action"] and
                    step["slots"].get("root/delta") != ref["slots"].get("root/delta")):
                lines.append(f"{key} reached the reference action with a different delta.")
    return "\n".join(lines)
