"""Reference for the #105 depth-two dialogue and archived replies used in #106."""
from itertools import product
import doubt
import organ
import turn

ACTIONS = ("close", "open")
ROLES = ("index", "left", "right")
GENOMES = tuple(product(*([range(5)] * 3 + [range(2)] * 4)))


def target(bits):
    selector, left, right = bits
    return right if selector else left


def converse(genome, names, ask):
    history = []
    node = 0
    while genome[node] not in (0, 1):
        request = "read " + names[genome[node] - 2]
        reply = ask(request)
        history.append((request, reply))
        node = 2 * node + 1 + int(reply)
    return history, ACTIONS[genome[node]]


def cases(root, groups):
    cues, scores, _ = turn.load(root, "fresh", groups)
    for names in groups:
        for order, bits in product(turn.ORDERS, organ.CUBE):
            lines = tuple(names[i] for i in order)
            values = tuple(bits[i] for i in order)
            responses = []
            for role in range(3):
                prompt = organ.scene(lines, values, order.index(role))
                _, answer = turn.respond(prompt, cues, scores.__getitem__, doubt.HEADS)
                responses.append(int(answer))
            yield names, lines, bits, tuple(responses)
