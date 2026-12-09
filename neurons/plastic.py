"""Plastic links: reading and writing in one act (thread "Unify reading and writing in links", 2026-12-09; neurons/PLAN.md, type 6).

Owner 12-09: "We are still missing unifying the reading and writing like real neurons do." In every part so far a link only READS: activity
flows through a frozen weight, and anything that must be remembered is written by a separate piece (the memory bit, the counter, the TM's
write beat). In a real synapse the same spike that passes a signal also changes the synapse it passed through. So here a link is

    w_eff = w * (1 + tanh(s))        w: the FAST part, what the school trained (frozen on the shelf)
                                     s: a SLOW trace that the link's own traffic writes, and that fades back to 0 (w_eff -> w)
    s <- (1 - lam) s + eta (a pre post + b pre + c post)

pre = what the link carries (sender's rate or the sensor value, >= 0), post = the listener's rate ((h + 1) / 2 for an untyped point, which
rests at -1). The RULE is five numbers (eta, lam, a, b, c), the same for every link of a class: a = Hebbian (+) / anti-Hebbian (-), b =
use-dependent (- = depression, + = facilitation), c = listener-driven. They are SCHOOLED (learned by backprop through the episode; the
part's links stay frozen), not hand-set. Local: a link only sees its own pre and post. Density-safe: s multiplies a link that is already
averaged (w / m), so copies of a point carry the same trace.

Rung 2 of the cognition backlog (habituation) puts the rule on the INPUT links (sensor channel -> point), as in the Aplysia gill reflex
(the sensory -> motor synapse depresses with use). The same Rule applies to recurrent links (RecTrace below) for later rungs (association,
the "tired of this action" switch, a head that marks where it has been).

Also here, as the control: ADAPTING points (neurons/PLAN.md type 3): a point-level fatigue f <- (1 - lam) f + eta post that subtracts
g f from the drive. It tires the NEURON, so it cannot tell which input made it tired; plastic links tire one LINK.

PlasticRing(p, N, m, rng, B, rule=..., adapt=...) is neurons/typed.TypedRing (KI = 0: the vision eye ring) with C input channels per column.
"""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import typed as TY
F = torch.nn.functional


def inv_softplus(v): return float(np.log(np.expm1(v)))


class Rule(torch.nn.Module):
    """a plasticity rule: five constants. trace(s, pre, post) -> new s. eta = softplus, lam = sigmoid (both positive)."""
    def __init__(self, eta=0.05, lam=0.02, a=0.0, b=0.0, c=0.0):
        super().__init__()
        self.eta_raw = torch.nn.Parameter(torch.tensor(inv_softplus(eta))); self.lam_raw = torch.nn.Parameter(torch.logit(torch.tensor(lam)))
        self.abc = torch.nn.Parameter(torch.tensor([a, b, c], dtype=torch.float32))

    def consts(self):
        return dict(eta=F.softplus(self.eta_raw), lam=torch.sigmoid(self.lam_raw), a=self.abc[0], b=self.abc[1], c=self.abc[2])

    def trace(self, s, pre, post):
        k = self.consts(); return (1 - k['lam']) * s + k['eta'] * (k['a'] * pre * post + k['b'] * pre + k['c'] * post)

    def describe(self):
        k = {n: round(float(v), 4) for n, v in self.consts().items()}; k['recovery_ticks'] = round(1 / k['lam'], 1); return k


class Adapt(torch.nn.Module):
    """adapting points (control): fatigue f <- (1 - lam) f + eta post; drive -= g f. Three constants."""
    def __init__(self, eta=0.05, lam=0.02, g=1.0):
        super().__init__()
        self.eta_raw = torch.nn.Parameter(torch.tensor(inv_softplus(eta))); self.lam_raw = torch.nn.Parameter(torch.logit(torch.tensor(lam)))
        self.g_raw = torch.nn.Parameter(torch.tensor(inv_softplus(g)))

    def consts(self): return dict(eta=F.softplus(self.eta_raw), lam=torch.sigmoid(self.lam_raw), g=F.softplus(self.g_raw))

    def describe(self):
        k = {n: round(float(v), 4) for n, v in self.consts().items()}; k['recovery_ticks'] = round(1 / k['lam'], 1); return k


def rate(h): return (h + 1) / 2          # untyped points rest near -1 (silent) and fire toward +1


class PlasticRing(TY.TypedRing):
    """TypedRing (untyped part, KI = 0) whose input links carry a slow trace written by their own traffic (rule), and/or whose points
    adapt (adapt). Either may be None (rule=None, adapt=None is exactly TypedRing)."""
    def __init__(self, p, N, m=1.0, rng=None, B=1, jitter=None, rule=None, adapt=None):
        super().__init__(p, N, m, rng, B, jitter); self.rule, self.adapt = rule, adapt
        self.gin_all = p['gin'][self.pt]            # [n, C]
        self.reset(B)

    def reset(self, B):
        super().reset(B); C = self.gin_all.shape[1] if hasattr(self, 'gin_all') else 1
        self.s = torch.zeros(B, self.n, C); self.f = torch.zeros(B, self.n)

    def step(self, x, noise=0.0):
        """x [B, N, C] -> read-outs [B, N]"""
        h = self.h; pre = x[:, self.col]                                  # [B, n, C]: what each input link carries
        g = self.gin_all[None] * (1 + torch.tanh(self.s)) if self.rule is not None else self.gin_all[None]
        drive = (pre * g).sum(-1) + self.bias
        if self.adapt is not None: drive = drive - self.adapt.consts()['g'] * self.f
        u = self.A * h + h @ self.W.T + drive
        h = (1 - self.alpha) * h + self.alpha * torch.tanh(u)
        if noise: h = h + noise * torch.randn_like(h)
        post = rate(h)
        if self.rule is not None: self.s = self.rule.trace(self.s, pre, post[..., None])    # the link's own traffic writes it
        if self.adapt is not None:
            k = self.adapt.consts(); self.f = (1 - k['lam']) * self.f + k['eta'] * post
        self.h = h; return self.readout(h)


class RecTrace:
    """the same Rule on recurrent links (for later rungs): S [B, n, n], W_eff = W * (1 + tanh(S)); pre = sender rate, post = listener rate.
    Dense, so keep rings small (n <= ~400) when training through it."""
    def __init__(self, rule, W, B):
        self.rule, self.W = rule, W; self.S = torch.zeros(B, *W.shape)

    def hear(self, h):
        return torch.einsum('bij,bj->bi', self.W[None] * (1 + torch.tanh(self.S)), h)

    def write(self, h):
        r = rate(h); self.S = self.rule.trace(self.S, r[:, None, :], r[:, :, None])
