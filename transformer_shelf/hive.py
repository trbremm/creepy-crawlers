"""Run python -m transformer_shelf.hive from the root. All scoring is offline."""
import json
from pathlib import Path
import sys

import torch

from .channel import WORLD, QUESTIONS, answers, bounds, entropy, information
from .packet import CODES, Packet
from .radial import radial

HOME = Path(__file__).resolve().parents[1] / "agent_shelf/information"


def traces():
    # The archived reader scripts import neighbouring files by short names.
    sys.path.insert(0, str(HOME))
    try:
        import dialogue
        from channel_collect import GROUPS
    finally:
        sys.path.remove(str(HOME))
    t = dialogue.turn
    for label, root, groups in [("archive", t.ROOT, t.TEST), ("transfer", HOME/"channel121", GROUPS)]:
        rows = list(dialogue.cases(root, groups))
        replies = {(lines, x): y for _, lines, x, y in rows}
        assert len(rows) == len(replies) == 48 * len(groups)
        gaze = [[0, 0], [0, 0]]
        bank, scores, _ = t.load(root, "fresh", groups)
        example = None
        for names, lines, x, heard in rows:
            for j, name in enumerate(names):
                slot = lines.index(name)
                prompt = t.o.scene(lines, tuple(x[names.index(n)] for n in lines), slot)
                aim, v = t.respond(prompt, bank, scores.__getitem__, dialogue.doubt.HEADS)
                assert v == heard[j]
                gaze[int(aim == slot)][int(v == x[j])] += 1
            other = replies[lines[::-1], x]
            if example is None and x == heard and heard[0] != other[0]:
                example = dict(names=names, lines=lines, truth=x, heard=heard, reversed=other)
        yield label, groups, [x for _, _, x, _ in rows], [y for _, _, _, y in rows], [
            replies[lines[::-1], x] for _, lines, x, _ in rows], dict(gaze=gaze, example=example)


def counts(y, truth, groups):
    hits = y.eq(truth)
    return dict(total=int(hits.sum()), singles=int(hits[:, :3].sum()),
                pairs=int(hits[:, 3:].sum()),
                by_group=hits.reshape(groups, -1).sum(1).tolist())


def replay(block, x, heard, reverse, groups, ideal=False):
    message = block.send(torch.tensor(heard))
    codes = (message @ torch.tensor([2, 1])).tolist()
    truth = torch.tensor(list(map(answers, x)))
    target = torch.tensor(list(map(answers, heard)))
    guess = torch.stack([block.receive(message, q) for q in QUESTIONS], 1)
    oracle = 0
    for column in truth.T:
        for i in range(4):
            group = column[torch.tensor(codes) == i]
            oracle += max(int(group.sum()), int(len(group)-group.sum()))
    out = dict(H=entropy(codes), I_world=information(codes, x),
               I=[information(codes, y.tolist()) for y in truth.T],
               ceiling=oracle, immediate=counts(guess, truth, groups))
    if block.decoder[..., -1].any():
        return out
    for mode, source in [("same", heard), ("reverse", reverse)]:
        reads = torch.zeros_like(truth)
        bank = torch.tensor(source)
        results = []
        for j, q in enumerate(QUESTIONS):
            def ask(rows, lanes):
                reads[rows, j] = lanes + 1
                return bank[rows, lanes]
            results.append(block.receive(message, q, ask))
        result = torch.stack(results, 1)
        if mode == "same":
            assert torch.equal(target, result)
        out[mode] = counts(result, truth, groups)
        out[mode]["repaired"] = int(((result == truth) & (target != truth)).sum())
        out[mode]["spoiled"] = int(((result != truth) & (target == truth)).sum())
        out[mode]["requests"] = [(reads == k).sum().item() for k in (1, 2, 3)]
        out[mode]["by_group_reads"] = reads.bool().reshape(groups, -1).sum(1).tolist()
        if ideal:
            assert reads.bool().sum() == 24
    return out


def experiment():
    torch.set_num_threads(1)
    switch = radial("branch", 11)
    blocks = {name: Packet(name, switch=switch) for name in CODES}
    blocks["direct"] = Packet("relations", direct=True, switch=switch)
    report = {"bounds": bounds()}
    for label, groups, x, heard, reverse, diagnostics in [
            ("ideal", [tuple("ABC")], WORLD, WORLD, WORLD, {}), *traces()]:
        rows = {name: replay(block, x, heard, reverse, len(groups), label == "ideal")
                for name, block in blocks.items()}
        report[label] = dict(groups=groups, cases=len(x)*6,
                             wrong_bits=int((torch.tensor(x) != torch.tensor(heard)).sum()),
                             codes=rows, **diagnostics)
    return report


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
