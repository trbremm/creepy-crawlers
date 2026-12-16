"""Check the cost and contracts of the human-readable research board."""

from hashlib import sha256

from agent_shelf.compose import ROOT, compose

EXAMPLES = {
    "observe": ("Run 4 records 82 ms.", "Slow, therefore tired."),
    "relate": ("68 to 82 ms gives +14 ms.", "The time fell."),
    "bind": ("Pip took 82 ms. Max took 68.", "Pip took Max's 68 ms."),
    "compare": ("Claim 68, trace 82. They differ.", "Disagreement, source discarded."),
    "challenge": (
        "Swap the labels to separate name bias from speed.",
        "The first guess must be true.",
    ),
    "recover": ("Read Pip's finish in run 4.", "Guess it from the deadline."),
    "revise": ("Correct the start to 76. The finish stays 82.", "Change the finish as well."),
    "abstain": ("The weather is unrecorded.", "It was sunny."),
}


def cards():
    text = (ROOT / "communication.board").read_text(encoding="utf-8")
    compose(text)
    result = {}
    for name, (example, counterexample) in EXAMPLES.items():
        data = (ROOT / "parts" / (name + ".md")).read_bytes()
        signature, body = data.decode().split("\n", 1)
        result[name] = {
            "signature": signature.strip(),
            "version": sha256(data).hexdigest(),
            "instruction_bytes": len(body.strip().encode()),
            "example": example,
            "counterexample": counterexample,
        }
    return result
