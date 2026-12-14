"""Diagnostic after the paired school. python -m transformer_shelf.dialect_stage"""
import torch
from torch.nn import functional as F
from .dialect import ROOT, SEEDS, X, Y, FLIP, LESSONS, models, writer, reader, editor, freeze


def stage(seed, control=False):
    m = models(seed)
    trace = []
    left, right, _ = torch.tensor(LESSONS).T
    if control:
        original = torch.load(ROOT/"contrast29.pt", weights_only=True)
        m[0].load_state_dict({k[2:]: v for k, v in original["weights"].items() if k.startswith("0.")})
    else:
        opt = torch.optim.AdamW(m[0].parameters(), lr=.006)
        best = len(LESSONS)+1
        for step in range(80):
            logits = m[0](X)[:, -1]
            if best:
                # The writer proposes entire lexicons. No assigned symbol or positive pair.
                samples = torch.multinomial(logits.detach().softmax(1), 512, replacement=True).T
                errors = (samples[:, left] == samples[:, right]).sum(1)
                k = errors.argmin()
                if int(errors[k]) < best:
                    best, target = int(errors[k]), samples[k].clone()
                    trace.append((step, best, target.tolist()))
            opt.zero_grad()
            F.cross_entropy(logits, target).backward()
            opt.step()
    ids = writer(m).detach().argmax(1)
    for module, steps in [(1, 80), (2, 160)]:
        opt = torch.optim.AdamW(m[module].parameters(), lr=.006)
        r = reader(m).detach()
        for _ in range(steps):
            if module == 1:
                p = reader(m)[ids].gather(2, Y.unsqueeze(2)).squeeze(2)
            else:
                predicted = (editor(m)[ids].flatten(0, 1) @ r.flatten(1)).reshape(8, 3, 3, 2)
                p = predicted.gather(3, Y[FLIP].unsqueeze(3)).squeeze(3)
            opt.zero_grad()
            (-p.clamp_min(1e-12).log().mean()).backward()
            opt.step()
    path = ROOT / f"{'refit' if control else 'stage'}{seed}.pt"
    torch.save(dict(weights=m.state_dict(), history={}, lessons=trace), path)
    d = freeze(path)
    print(path.stem, trace, d["w"], int((torch.tensor(d["r"])[d["w"]] == Y).sum()),
          int((reader(m).argmax(2)[editor(m).argmax(2)[ids]] == Y[FLIP]).sum()), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in SEEDS:
        stage(seed)
    stage(29, True)
