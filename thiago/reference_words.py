"""Frozen 2d49cdfb comparison only. Excluded from installation."""
PHRASES = {
    "explore": ("explore", "explore this", "explore it"),
    "challenge": ("challenge", "challenge this", "challenge it", "challenge the assumptions"),
    "consolidate": ("consolidate", "consolidate this", "consolidate the findings"),
    "demonstrate": ("demonstrate", "show me", "show me this", "show me how it works"),
}


def category(prompt):
    """Only direct requests in a closed vocabulary supply action labels."""
    key = " ".join(prompt.casefold().split()).rstrip(".!")
    for action, phrases in PHRASES.items():
        if key in phrases:
            return action
    return "question" if key.endswith("?") else "other"
