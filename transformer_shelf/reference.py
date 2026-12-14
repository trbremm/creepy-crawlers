"""Learn a one-bit witness before the later lane and reply are known."""
from pathlib import Path

import torch
from torch import nn
import torch.nn.functional as F

from .channel import WORLD

ROOT = Path(__file__).with_name("reference125")
SEEDS = (11, 29, 47)


def exercises():
    old = torch.tensor(WORLD).repeat_interleave(6, dim=0)
    lane = torch.arange(3).repeat_interleave(2).repeat(8)
    new = torch.arange(2).repeat(24)
    return old, lane, new


class Monitor(nn.Module):
    """The sender and receiver share weights across all worlds and questions."""

    def __init__(self, mode="learned"):
        super().__init__()
        if mode not in ("learned", "anchor", "none"):
            raise ValueError(mode)
        self.mode = mode
        self.sender = nn.Sequential(nn.Linear(3, 12), nn.Tanh(), nn.Linear(12, 1))
        self.receiver = nn.Sequential(nn.Linear(7, 48), nn.Tanh(), nn.Linear(48, 1))

    def probability(self, old):
        if self.mode == "learned":
            return self.sender(old.float()*2-1).squeeze(-1).sigmoid()
        if self.mode == "anchor":
            return old[:, 0].float()
        return torch.zeros_like(old[:, 0], dtype=torch.float)

    def seal(self, old):
        return (self.probability(old) > .5).long()

    def score(self, packet, tag, lane, reply):
        x = torch.cat((packet, tag[:, None], F.one_hot(lane, 3), reply[:, None]), 1)
        return self.receiver(2*x.float()-1).squeeze(-1)

    def alarm(self, packet, tag, lane, reply):
        return self.score(packet, tag, lane, reply) > 0

    @classmethod
    def load(cls, mode, seed, root=ROOT):
        model = cls(mode)
        model.load_state_dict(torch.load(root / f"{mode}-{seed}.pt",
                                         map_location="cpu", weights_only=True))
        return model.requires_grad_(False).eval()


def fit(mode, seed, packet):
    torch.manual_seed(seed)
    model = Monitor(mode)
    old, lane, new = exercises()
    y = (old.gather(1, lane[:, None]).flatten() != new).float()
    opt = torch.optim.Adam(model.parameters(), lr=.035)
    for _ in range(600):
        # Marginalize both discrete messages. No continuous sender score
        # ever enters the receiver, even during optimization.
        p = model.probability(old)
        loss = 0
        for bit, weight in enumerate((1-p, p)):
            z = model.score(packet, torch.full_like(new, bit), lane, new)
            loss = loss + (weight * F.binary_cross_entropy_with_logits(
                z, y, reduction="none")).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model


def school(root):
    from .packet import Packet
    torch.set_num_threads(1)
    root.mkdir()
    packet = Packet("relations").send(exercises()[0])
    for seed in SEEDS:
        for mode in ("learned", "anchor", "none"):
            model = fit(mode, seed, packet)
            torch.save(model.state_dict(), root / f"{mode}-{seed}.pt")


def combine(block, packet, lane, reply):
    """Orient the packet using the named lane, then read all three values."""
    offsets = torch.cat((torch.zeros_like(reply[:, None]), packet), dim=1)
    flip = offsets.gather(1, lane[:, None]).flatten()
    a = block.choose(flip, reply, 1-reply)
    return torch.stack([block.receive(packet, q, lambda rows, _: a[rows])
                        for q in "ABC"], 1)


def guarded(block, monitor, packet, tag, lane, reply):
    """Return original row indices and decoded triples for accepted rows only."""
    alarm = monitor.alarm(packet, tag, lane, reply)
    keep = (~alarm).nonzero().flatten()
    if not len(keep):
        return keep, packet.new_empty((0, 3))
    return keep, combine(block, packet[keep], lane[keep], reply[keep])


if __name__ == "__main__":
    import sys
    school(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
