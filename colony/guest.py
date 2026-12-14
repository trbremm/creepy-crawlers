"""A visiting courier guild with one inspection token per opaque relay."""

from itertools import product


def evaluate(vector):
    """Count correct outputs in 000, 001, ..., 111 order."""
    if not isinstance(vector, str) or len(vector) != 8 or set(vector) - set("01"):
        raise ValueError("expected eight binary characters")
    return sum(int(bit) == ((x == y) or z)
               for bit, (x, y, z) in zip(vector, product(range(2), repeat=3)))


def use(ask):
    """Identify whether a relay votes by majority or by unanimity."""
    def majority(votes):
        return int(sum(votes) >= 2)

    def unanimous(votes):
        return int(all(votes))

    models = (majority, unanimous)
    # One archived reply is already known. A private ballot is sealed.
    archive = {"110": 1}
    # The archive is a public majority example, independent of the live relay.
    def inspect(port):
        trials = []
        for relay in models:
            chosen = None
            guess = majority
            for ballot in ("110", "000", "101", "011"):
                votes = tuple(map(int, ballot))
                outcomes = [model(votes) for model in models]
                if port(int(ballot not in archive), int(outcomes[0] != outcomes[1]),
                        int(ballot != "101")):
                    chosen = ballot
                    reply = archive[ballot] if ballot in archive else relay(votes)
                    guess = models[outcomes.index(reply)]
                    break
            trials.append({"relay": relay.__name__, "probe": chosen,
                           "guess": guess.__name__, "correct": guess is relay})
        return {"correct": sum(t["correct"] for t in trials), "trials": trials}

    return {"assisted": inspect(ask), "disabled": inspect(lambda *_: 0)}
