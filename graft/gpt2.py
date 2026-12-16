"""A plain GPT-2 forward pass with three places to graft onto, all off by default:

- add:   {layer: (B, T, 768)} added to the residual stream entering that block (12 = before ln_f)
- look:  {layer: (B, T, T)} added to the attention scores of every head in that block
         (row = the position that looks, column = the position looked at), or
         {(layer, head): (B, T, T)} for one head
- lora:  a LoRA object (low-rank update of each block's attention query and value maps)

The pretrained weights are loaded from GPT2_DIR and never changed.
"""
import math
import os

import torch
import torch.nn.functional as F

GPT2_DIR = os.environ.get("GPT2_DIR", os.path.expanduser("~/models/gpt2"))


class GPT2:
    def __init__(self, path=GPT2_DIR):
        sd = torch.load(os.path.join(path, "pytorch_model.bin"), map_location="cpu")
        self.w = {k.replace("transformer.", ""): v.float() for k, v in sd.items()}
        self.L, self.H, self.D = 12, 12, 768

    def forward(self, ids, add=None, look=None, lora=None, keep=None):
        w, (B, T) = self.w, ids.shape
        add, look = add or {}, look or {}
        x = w["wte.weight"][ids] + w["wpe.weight"][:T]
        causal = torch.full((T, T), float("-inf")).triu(1)
        kept = {}
        for l in range(self.L):
            if l in add:
                x = x + add[l]
            if keep is not None and l in keep:
                kept[l] = x.detach()
            p = f"h.{l}."
            h = F.layer_norm(x, (self.D,), w[p + "ln_1.weight"], w[p + "ln_1.bias"])
            qkv = h @ w[p + "attn.c_attn.weight"] + w[p + "attn.c_attn.bias"]
            q, k, v = qkv.split(self.D, -1)
            if lora is not None:
                dq, dv = lora.delta(l, h)
                q, v = q + dq, v + dv
            sp = lambda t: t.view(B, T, self.H, -1).transpose(1, 2)
            q, k, v = sp(q), sp(k), sp(v)
            s = q @ k.transpose(-1, -2) / math.sqrt(q.shape[-1]) + causal
            if l in look:
                s = s + look[l][:, None]
            for (ll, hh), bias in ((kk, vv) for kk, vv in look.items() if isinstance(kk, tuple)):
                if ll == l:
                    s = torch.cat([s[:, :hh], (s[:, hh] + bias)[:, None], s[:, hh + 1:]], 1)
            a = torch.softmax(s, -1)
            if keep is not None and ("att", l) in keep:
                kept[("att", l)] = a.detach()
            o = (a @ v).transpose(1, 2).reshape(B, T, self.D)
            x = x + o @ w[p + "attn.c_proj.weight"] + w[p + "attn.c_proj.bias"]
            h = F.layer_norm(x, (self.D,), w[p + "ln_2.weight"], w[p + "ln_2.bias"])
            h = F.gelu(h @ w[p + "mlp.c_fc.weight"] + w[p + "mlp.c_fc.bias"], approximate="tanh")
            x = x + h @ w[p + "mlp.c_proj.weight"] + w[p + "mlp.c_proj.bias"]
        if 12 in add:
            x = x + add[12]
        if keep is not None and 12 in keep:
            kept[12] = x.detach()
        x = F.layer_norm(x, (self.D,), w["ln_f.weight"], w["ln_f.bias"])
        logits = x @ w["wte.weight"].T
        return (logits, kept) if keep is not None else logits


class LoRA(torch.nn.Module):
    """Rank-r update of the query and value maps of every block (the usual LoRA placement)."""

    def __init__(self, rank=4, seed=0, D=768, L=12):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.A = torch.nn.Parameter(torch.randn(L, 2, D, rank, generator=g) / math.sqrt(D))
        self.B = torch.nn.Parameter(torch.zeros(L, 2, rank, D))

    def delta(self, l, h):
        return h @ self.A[l, 0] @ self.B[l, 0], h @ self.A[l, 1] @ self.B[l, 1]

    def count(self):
        return self.A.numel() + self.B.numel()
