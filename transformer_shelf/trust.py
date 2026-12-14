"""Choose between conflicting named replies using frozen reader evidence."""
import argparse
from pathlib import Path
import json
import sys
import torch
from torch import nn
from torch.nn import functional as F

from .hive import HOME
from .packet import Packet
from .reference import Monitor, combine, SEEDS

ROOT = Path(__file__).with_name("trust127")


def sources():
    sys.path.insert(0, str(HOME))
    try:
        import doubt
        import channel_collect
        import reference_collect
        import trust_collect
    finally:
        sys.path.remove(str(HOME))
    return doubt, [(doubt.t.ROOT, doubt.t.TEST), (doubt.ROOT, doubt.GROUPS),
                   (HOME/"channel121", channel_collect.GROUPS),
                   (HOME/"reference125", reference_collect.GROUPS),
                   (HOME/"trust127", trust_collect.GROUPS)]


def read(d, names, x, order, target, bank, scores):
    t = d.t
    lines = tuple(names[i] for i in order)
    p = t.o.scene(lines, tuple(x[i] for i in order), order.index(target))
    used = []
    def lookup(q):
        used.append(float(scores[q]))
        return used[-1]
    _, value = t.respond(p, bank, lookup, d.HEADS)
    votes = sorted(bank[t.mask(p)][d.HEADS].mean(0))
    low, high = used
    margin = high-low-t.TREE[1]
    assert int(margin >= 0) == value
    return int(value), [low, high, abs(margin), float(votes[-1]-votes[-2])]


def collect(d, source):
    root, groups = source
    t = d.t
    bank, scores, _ = t.load(root, "fresh", groups)
    rows = []
    for names in groups:
        for x in t.o.CUBE:
            reads = {order: [read(d, names, x, order, j, bank, scores) for j in range(3)]
                     for order in t.ORDERS}
            for order, a in reads.items():
                b = reads[order[::-1]]
                for j in range(3):
                    rows.append((x, [v for v,_ in a], j, b[j][0], [a[j][1], b[j][1]]))
    return rows


def batch(rows):
    x, old, lane, new, features = map(torch.tensor, zip(*rows))
    y = (x.gather(1, lane[:, None]).flatten() == new).float()
    return x, old, lane, new, features, y


def scorer():
    return nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 1, bias=False))


def school(root=ROOT):
    d, sets = sources()
    root.mkdir()
    rows = [r for s in sets[:-1] for r in collect(d,s) if r[1][r[2]] != r[3]]
    *_, f, y = batch(rows)
    mean, std = f.mean((0,1)), f.std((0,1)).clamp_min(1e-6)
    for seed in SEEDS:
        torch.manual_seed(seed)
        model = scorer()
        opt = torch.optim.AdamW(model.parameters(), lr=.025, weight_decay=.02)
        for _ in range(240):
            a,b = model((f-mean)/std).squeeze(-1).unbind(1)
            loss = F.binary_cross_entropy_with_logits(b-a,y)
            opt.zero_grad()
            loss.backward()
            opt.step()
        torch.save(dict(net=model.state_dict(), mean=mean, std=std, n=len(rows)),
                   root / f"score-{seed}.pt")


def choose(seed, f, root=ROOT):
    state = torch.load(root / f"score-{seed}.pt", weights_only=True, map_location="cpu")
    model = scorer()
    model.load_state_dict(state["net"])
    a,b = model((f-state["mean"])/state["std"]).squeeze(-1).unbind(1)
    return b > a, state["n"]


@torch.inference_mode()
def replay(root=ROOT):
    d, sets = sources()
    groups = sets[-1][1]
    train_names = {name for _, gs in sets[:-1] for group in gs for name in group}
    assert not set(groups).intersection(g for _, gs in sets[:-1] for g in gs)
    overlap = [sorted(train_names.intersection(group)) for group in groups]
    x, old, lane, new, f, y = batch(collect(d, sets[-1]))
    monitor = Monitor.load("learned", 11)
    block = Packet("relations")
    packet = block.send(old)
    alarm = monitor.alarm(packet, monitor.seal(old), lane, new)
    restored = combine(block, packet, lane, torch.where(alarm, 1-new, new))
    assert torch.equal(restored, old)
    novel = torch.tensor([not g for g in overlap]).repeat_interleave(144)
    # Binary disagreement means that the other candidate is the opposite bit.
    assert torch.equal(alarm, old.gather(1, lane[:,None]).flatten() != new)
    baseline = torch.zeros_like(alarm)
    decisions = dict(old=baseline, new=~baseline, zero=new==0, one=new==1,
                     margin=f[:,1,2]>f[:,0,2])
    for seed in SEEDS:
        picks, n = choose(seed, f, root)
        decisions[str(seed)] = picks
        decisions[f"swap-{seed}"] = choose(seed, f.flip(1), root)[0]
        decisions[f"blank-{seed}"] = choose(seed, torch.zeros_like(f), root)[0]
    report = dict(train_disagreements=n, groups=groups, reused_names=overlap, checks=len(x),
                  changed=int(alarm.sum()), novel_changed=int((alarm & novel).sum()),
                  stable_errors=int((x[~alarm]!=old[~alarm]).sum()),
                  by_group=alarm.view(len(groups),-1).sum(1).tolist(), methods={})
    for name, take_new in decisions.items():
        reply = torch.where(alarm & ~take_new, 1-new, new)
        decoded = combine(block, packet, lane, reply)
        # Post-hoc wiring control. Keep the two other facts and rewrite the
        # relations. Only the monitor and new reply supply the old orientation.
        edited = restored.scatter(1, lane[:, None], reply[:, None])
        local = combine(block, block.send(edited), lane, reply)
        assert torch.equal(local, edited)
        correct = decoded.gather(1,lane[:,None]).flatten() == x.gather(1,lane[:,None]).flatten()
        assert torch.equal(correct[alarm], (take_new == y.bool())[alarm])
        improved = (decoded == x) & (old != x)
        harmed = (decoded != x) & (old == x)
        report["methods"][name] = dict(anchor=int(correct[alarm].sum()),
            novel_anchor=int(correct[alarm & novel].sum()),
            local_bits=int((local == x).sum()), local_triples=int((local == x).all(1).sum()),
            novel_local_bits=int((local[novel] == x[novel]).sum()),
            novel_bits=int((decoded[novel] == x[novel]).sum()),
            repaired=int(improved.sum()), spoiled=int(harmed.sum()),
            switches=int((alarm & take_new).sum()),
            corrected_anchor_hurt_others=int((alarm & take_new & correct & (harmed.sum(1)==2)).sum()),
            bits=int((decoded==x).sum()), triples=int((decoded==x).all(1).sum()),
            by_group=(correct & alarm).view(len(groups),-1).sum(1).tolist(),
            true_zero=int((correct & alarm & (reply==0)).sum()),
            true_one=int((correct & alarm & (reply==1)).sum()))
        if name == "11":
            cases = (alarm & take_new & correct & (harmed.sum(1)==2)).nonzero().flatten()
            if len(cases):
                i = int(cases[0])
                group = groups[i//144]
                order = d.t.ORDERS[(i//3)%6]
                report["example"] = dict(names=group, lines=[group[j] for j in order],
                    truth=x[i].tolist(), old=old[i].tolist(), lane=int(lane[i]),
                    new=int(new[i]), packet=packet[i].tolist(), decoded=decoded[i].tolist())
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, help="fit in a new directory and replay")
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.train:
        school(args.train)
    print(json.dumps(replay(args.train or ROOT), indent=2))
