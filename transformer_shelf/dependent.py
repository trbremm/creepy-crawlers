"""Replay a changed reference with four preceding binary changes per lane."""
import argparse
import itertools
import json
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F

from . import trust
from .packet import Packet
from .reference import Monitor, SEEDS, combine, exercises

ROOT = Path(__file__).with_name("dependent135")


def tokens(ids):
    # Each bit records whether that fact flipped at a previous step.
    return ((ids[..., None] >> torch.arange(4)) % 2).float() * 2 - 1


class Recall(nn.Module):
    """Single cross-attention head. Shared scale across time, learned null key."""
    def __init__(self):
        super().__init__()
        self.scale = nn.Parameter(torch.randn(()))
        self.null = nn.Parameter(torch.randn(()))

    def forward(self, history, lane):
        q = tokens(history)
        key = q[torch.arange(len(q)), lane]
        score = (q @ key.unsqueeze(-1)) * self.scale
        # Attention values are change (1) and hold (0).
        weights = torch.cat((score, self.null.expand_as(score)), -1).softmax(-1)
        return weights[..., 0]


def school(root):
    root.mkdir()
    key = torch.arange(8)
    pairs = torch.stack([key] + [key ^ (1 << j) for j in range(4)], 1)
    target = torch.zeros_like(pairs, dtype=torch.float)
    target[:, 0] = 1
    for seed in SEEDS:
        torch.manual_seed(seed)
        head = Recall()
        opt = torch.optim.Adam(head.parameters(), lr=.1)
        for _ in range(240):
            loss = F.binary_cross_entropy(head(pairs, key * 0), target)
            opt.zero_grad()
            loss.backward()
            opt.step()
        torch.save(head.state_dict(), root / f"head-{seed}.pt")


def load(seed, root=ROOT):
    head = Recall()
    head.load_state_dict(torch.load(root / f"head-{seed}.pt", weights_only=True))
    return head.eval()


def revise(block, packet, lane, reply, alarm, accepted, head, history):
    old = combine(block, packet, lane, torch.where(alarm, 1-reply, reply))
    change = (alarm & accepted)[:, None] & (head(history, lane) > .5)
    edited = block.choose(change.long(), old, 1-old)
    wire = block.send(edited)
    anchor = torch.where(alarm & ~accepted, 1-reply, reply)
    return wire, combine(block, wire, lane, anchor)


def scenarios():
    old, lane, reply = exercises()
    flip = old[torch.arange(len(old)), lane] != reply
    old, lane, reply = old[flip], lane[flip], reply[flip]
    # Generate from latent sources. Zero is the edited source, 1,2 independent.
    groups = []
    for j in lane.tolist():
        for left, right in itertools.product((1, 0), (2, 0)):
            g = [left, right]
            g.insert(j, 0)
            groups.append(g)
    groups = torch.tensor(groups)
    old, lane, reply = [x.repeat_interleave(4, 0) for x in (old, lane, reply)]
    return old, lane, reply, groups


def metrics(old, packet, target, wanted, wire, decoded):
    def counts(before, after, got):
        changed = before != after
        wrong = got != after
        return dict(changed=int(changed.sum()), missed=int((changed & wrong).sum()),
                    valid=int((~changed).sum()), spoiled=int((~changed & wrong).sum()))
    return dict(exact=int((decoded == target).all(1).sum()), rows=len(old),
                facts=counts(old, target, decoded), relations=counts(packet, wanted, wire))


@torch.inference_mode()
def replay(root=ROOT):
    block = Packet("relations")
    monitor = Monitor.load("learned", 11)
    old, lane, reply, groups = scenarios()
    packet = block.send(old)
    alarm = monitor.alarm(packet, monitor.seal(old), lane, reply)
    assert alarm.all()
    target = old ^ (groups == 0).long()
    wanted = block.send(target)
    local = old.scatter(1, lane[:, None], reply[:, None])
    def measure(wire, values):
        return metrics(old, packet, target, wanted, wire, values)
    def control(wire):
        return measure(wire, combine(block, wire, lane, reply))
    same = groups == groups.gather(1, lane[:, None])
    explicit = torch.where(same, 1-old, old)
    report = dict(keep=control(packet), local=control(block.send(local)),
                  source_rule=control(block.send(explicit)), starts={})
    # Fixed independent histories are supplied for archived line-order changes.
    d, sets = trust.sources()
    truth, original, j, new, features, _ = trust.batch(trust.collect(d, sets[-1]))
    sent = block.send(original)
    flag = monitor.alarm(sent, monitor.seal(original), j, new)
    independent = torch.tensor([8, 9, 10]).expand_as(original)
    for seed in SEEDS:
        head = load(seed, root)
        codes = torch.arange(16)
        match = head(codes.expand(16, -1), codes) > .5
        # Every independent source draws one uniform 4-bit history.
        triples = torch.cartesian_prod(codes, codes, codes)
        linked = head(triples, torch.zeros(len(triples), dtype=torch.long)) > .5
        result = dict(pair_correct=int((match == torch.eye(16).bool()).sum()),
                      independent_false_links=int(linked[:, 1:].sum()),
                      independent_exact=int((linked == torch.tensor([1,0,0])).all(1).sum()),
                      scale=head.scale.item(), null=head.null.item())
        for shift in range(8):
            history = 8 + (groups + shift) % 8
            wire, decoded = revise(block, packet, lane, reply, alarm, alarm, head, history)
            result[f"rename{shift}"] = measure(wire, decoded)
            if shift == 0:
                rows = ((old == torch.tensor([0,1,0])).all(1) & (lane == 1))
                result["example"] = dict(history=history[rows].tolist(),
                                         wire=wire[rows].tolist(), facts=decoded[rows].tolist())
                shuffled = history.view(-1,4,3).roll(1,1).reshape_as(history)
                result["shuffle"] = measure(*revise(block, packet, lane, reply,
                                                     alarm, alarm, head, shuffled))
        take, _ = trust.choose(seed, features)
        _, output = revise(block, sent, j, new, flag, take, head, independent)
        baseline = combine(block, sent, j, torch.where(flag & ~take, 1-new, new))
        other = torch.arange(3) != j[:, None]
        result["archive"] = dict(rows=len(j), alarms=int(flag.sum()), accepted=int((flag & take).sum()),
            bits=int((output == truth).sum()), exact=int((output == truth).all(1).sum()),
            keep_bits=int((baseline == truth).sum()), other_changes=int(((output != original) & other).sum()),
            stable_errors=int((output[~flag] != truth[~flag]).sum()))
        report["starts"][seed] = result
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.train:
        school(args.train)
    print(json.dumps(replay(args.train or ROOT), indent=2))
