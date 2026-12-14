"""Two-bit hive packets and the receiver's optional one-bit read protocol."""
import torch
from .channel import WORLD, QUESTIONS, answers
from .radial import radial

# In lexicographic ABC order. Each integer is one two-bit packet.
CODES = {
    "raw": [2*a+b for a,b,c in WORLD],
    "relations": [2*(a^b)+(a^c) for a,b,c in WORLD],
    "balanced": [0,0,1,2,2,3,1,3],
    "immediate": [0,0,0,1,1,1,2,3],
}


def compile_receiver(code, direct=False):
    """Synthesize from the uniform ideal cube once. No model traces or fitting."""
    groups = [[x for x, m in zip(WORLD, CODES[code]) if m == i] for i in range(4)]
    tables = []
    for q in range(len(QUESTIONS)):
        row = []
        for g in groups:
            y = [answers(x)[q] for x in g]
            guess = int(2*sum(y) > len(y))
            lane, invert = -1, 0
            if len(set(y)) > 1:
                for j in range(3):
                    if direct and j != q:
                        continue
                    diffs = {x[j] ^ bit for x, bit in zip(g, y)}
                    if len(diffs) == 1:
                        lane, invert = j, diffs.pop()
                        break
            # guess, read flag, two address bits, inversion, impossible
            row.append([guess, int(lane >= 0), int(lane == 2), int(lane == 1),
                        invert, int(lane < 0 and len(set(y)) > 1)])
        tables.append(row)
    return torch.tensor(tables)


class Packet:
    """The branch checkpoint executes the binary decision trees at both ends."""

    def __init__(self, code, *, direct=False, switch=None):
        if direct and code != "relations":
            raise ValueError("Direct single reads require the relations code")
        self.switch = radial("branch", 11) if switch is None else switch
        wire = torch.tensor(CODES[code])
        self.encoder = torch.stack((wire // 2, wire % 2), -1)
        self.decoder = compile_receiver(code, direct)

    def choose(self, flag, left, right):
        return self.switch.bits(torch.stack(torch.broadcast_tensors(flag, left, right), -1))

    def lookup(self, bits, table):
        # The rightmost input bit splits adjacent leaves of the binary tree.
        layer = table.expand(len(bits), -1, -1)
        for flag in bits.flip(1).T:
            layer = self.choose(flag[:, None, None], layer[:, ::2], layer[:, 1::2])
        return layer.squeeze(1)

    def send(self, triples):
        return self.lookup(triples, self.encoder)

    def receive(self, message, question, ask=None):
        """ask(row indices, lane indices) returns only the requested bits."""
        guess, need, hi, lo, invert, impossible = self.lookup(
            message, self.decoder[QUESTIONS.index(question)]).T
        if ask is None:
            return guess
        if impossible.any():
            raise ValueError("No one-lane read resolves this message and question")
        rows = need.nonzero().flatten()
        if len(rows):
            reply = ask(rows, (2*hi+lo)[rows])
            guess = guess.clone()
            guess[rows] = self.choose(invert[rows], reply, 1-reply)
        return guess
