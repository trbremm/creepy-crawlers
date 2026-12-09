"""Plastic links for ANY shelf strip (owner 2026-12-09 19:39: tiredness and habituation "stacked at different levels of the movements and
behaviors, not just at the central controller"). neurons/plastic.py put the rule on a ring's sensor links; this wraps the strips the shelf
parts run in (density.DenseStrip, fieldpart.CloudStrip, both with W, A, base, isf, fidx, fw), so a reflex cell, a leg or muscle cell, a
steering part or a choice dial can carry the same kind of link without retraining the part:

    W_eff[b] = W * (1 + tanh S[b])           S: one slow trace per link per body, written by that link's own traffic
    S <- (1 - lam) S + eta (a pre post + b pre + c post)   (plastic.Rule: five schooled numbers, one set per level)

which links: links='input' (senders are field points: what the part hears from outside; the sea-slug / habituation place),
             links='all' (every link, e.g. a head that marks where it has been), or a bool mask [N, N].
rates: part points rest near -1, so their rate is (h + 1) / 2; field points carry an arrow component, so their rate is |h|.
With rule=None, or before any traffic (S = 0), step() is exactly the strip's own step (checked by `python library/plastic_strip.py`).
Dense trace [B, N, N]: fine for cells and short chains (N up to a few hundred points)."""
import os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'neurons'),):
    if p not in sys.path: sys.path.insert(0, p)
import port as PT
from plastic import Rule          # noqa: F401  (re-exported: the five-number rule)


class PlasticStrip:
    def __init__(self, strip, rule, links='input', B=1):
        self.s, self.rule = strip, rule; N = strip.W.shape[0]; isf = strip.isf.bool()
        if isinstance(links, torch.Tensor): self.mask = links.float()
        elif links == 'input': self.mask = (isf[None, :] & ~isf[:, None]).float()          # field sender -> part listener
        elif links == 'all': self.mask = torch.ones(N, N)
        else: raise ValueError(links)
        self.mask = self.mask * (strip.W != 0).float(); self.isf = isf; self.reset(B)

    def reset(self, B): self.S = torch.zeros(B, *self.s.W.shape)

    def rate(self, h): return torch.where(self.isf[None], h.abs(), (h + 1) / 2)

    def tiredness(self):
        """per listener point: mean (1 + tanh S) over its plastic links (1 = fresh, < 1 tired, > 1 strengthened) -> [B, N]"""
        f = (1 + torch.tanh(self.S)) * self.mask; n = self.mask.sum(1).clamp(min=1); return f.sum(-1) / n

    def step(self, h, fields=None, noise=0.0):
        s = self.s
        if self.rule is None: return s.step(h, fields, noise)
        Weff = s.W[None] * (1 + torch.tanh(self.S) * self.mask)
        hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(s.A * h + torch.einsum('bij,bj->bi', Weff, h) + s.base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        if s.fidx:
            fset = torch.einsum('bfc,nfc->bn', fields, s.fw) if fields is not None else torch.zeros_like(hn)
            hn = torch.where(s.isf[None], fset, hn)
        r_pre, r_post = self.rate(h), self.rate(hn)                 # the link carried h (pre) and its listener answered hn (post)
        self.S = self.rule.trace(self.S, r_pre[:, None, :], r_post[:, :, None]) * self.mask
        return hn, s.arrows(hn)


if __name__ == '__main__':
    # identity check: S = 0 and rule with eta ~ 0 -> the strip's own step, on a shelf relay chain at 1x and 2x
    import numpy as np, density as DN, lib
    p = lib.load('relay_avg_s3') if hasattr(lib, 'load') else torch.load(os.path.join(HERE, 'parts', 'relay_avg_s3.pt'))
    for m in (1.0, 2.0):
        st = DN.DenseStrip([None] + [p] * 4 + [None], m, True, np.random.default_rng(3)); B = 4
        r = Rule(eta=1e-12); ps = PlasticStrip(st, r, 'input', B)
        h1 = st.zeros(B); h2 = h1.clone(); worst = 0.0
        for t in range(30):
            f = torch.randn(B, len(st.fidx), 2) * 0.5
            h1, a1 = st.step(h1, f); h2, a2 = ps.step(h2, f); worst = max(worst, float((a1 - a2).abs().max()))
        print(f'm {m}: {st.N} points, {int(ps.mask.sum())} plastic input links, worst |plastic - strip| = {worst:.2e}')
