"""Offline and fresh frozen Smol reference checks. No fitting here."""
from collections import Counter
import json
import sys
import torch

from .channel import WORLD, information
from .hive import HOME, traces
from .packet import Packet
from .reference import Monitor, SEEDS, combine, exercises, guarded


def datasets():
    old, lane, new = exercises()
    yield "balanced", old, old, lane, new
    for name, _, truth, heard, reverse, _ in traces():
        yield name, *expand(truth, heard, reverse)
    sys.path.insert(0, str(HOME))
    try:
        import dialogue
        from reference_collect import GROUPS
    finally:
        sys.path.remove(str(HOME))
    rows = list(dialogue.cases(HOME / "reference125", GROUPS))
    bank = {(lines, x): y for _, lines, x, y in rows}
    assert len(bank) == len(rows) == 48 * len(GROUPS)
    yield "fresh", *expand([x for _, _, x, _ in rows], [y for _, _, _, y in rows],
                           [bank[lines[::-1], x] for _, lines, x, _ in rows])


def expand(truth, heard, reverse):
    return (torch.tensor(truth).repeat_interleave(3, 0),
            torch.tensor(heard).repeat_interleave(3, 0),
            torch.arange(3).repeat(len(truth)), torch.tensor(reverse).flatten())


def metrics(pred, changed):
    tp = int((pred & changed).sum())
    fp = int((pred & ~changed).sum())
    fn = int(changed.sum()) - tp
    tn = len(pred) - tp - fp - fn
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, balanced=.5*(tp/(tp+fn)+tn/(tn+fp)))


def evaluate(block, models, truth, old, lane, new):
    packet = block.send(old)
    changed = old.gather(1, lane[:, None]).flatten() != new
    visible = (packet[:, 0]*12 + packet[:, 1]*6 + lane*2 + new).tolist()
    labels = changed.tolist()
    hist = Counter(zip(visible, labels))
    ceiling = sum(max(hist[v, False], hist[v, True]) for v in set(visible))
    raw = combine(block, packet, lane, new)
    result = dict(n=len(old), changed=int(changed.sum()), majority_hits=ceiling,
                  stable_hits=int((~changed).sum()), info=information(visible, labels),
                  unguarded_true=int((raw == truth).sum()), old_true=int((old == truth).sum()),
                  unguarded_inconsistent=int((raw != old).sum()), models={})
    for key, model in models.items():
        tag = model.seal(old)
        pred = model.alarm(packet, tag, lane, new)
        r = metrics(pred, changed)
        if key.startswith("learned"):
            keep, decoded = guarded(block, model, packet, tag, lane, new)
            assert torch.equal(keep, (~pred).nonzero().flatten())
            # Secondary intervention only. A binary change has one inverse.
            rollback = combine(block, packet, lane, torch.where(pred, 1-new, new))
            r.update(accepted=len(keep), accepted_true=int((decoded == truth[keep]).sum()),
                     accepted_inconsistent=int((decoded != old[keep]).sum()),
                     rollback_true=int((rollback == truth).sum()),
                     rollback_inconsistent=int((rollback != old).sum()),
                     tag_flip=metrics(model.alarm(packet, 1-tag, lane, new), changed),
                     info=information(list(zip(visible, tag.tolist())), labels))
        result["models"][key] = r
    return result


@torch.inference_mode()
def experiment():
    torch.set_num_threads(1)
    block = Packet("relations")
    models = {f"{mode}-{s}": Monitor.load(mode, s)
              for mode in ("learned", "anchor", "none") for s in SEEDS}
    tags = {k: m.seal(torch.tensor(WORLD)).tolist() for k, m in models.items()}
    return dict(tags=tags, samples={name: evaluate(block, models, *data)
                                  for name, *data in datasets()})


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
