"""Load derived parts by source ID. The source weights stay frozen."""
from hashlib import sha256
from pathlib import Path
import io
import json

import numpy as np
import torch

from volumes.shelves import ROOT
from .material import Material

HERE = Path(__file__).parent
VERSION = "elastic-plastic-1"


def ring(th, r=.6, z=.5):
    return np.column_stack((r*np.cos(th), r*np.sin(th), np.broadcast_to(z, th.shape)))


def layout(p):
    if "state" in p:
        s = p["state"]
        sheets, h = p["sheets"], p["H"]
        n = max(16, 2*h+1)
        a = np.arange(n)*2*np.pi/n
        basis = np.stack([np.ones(n)] + [f(k*a) for k in range(1, h+1)
                                        for f in (np.cos, np.sin)], -1)
        r, z = [1/(1+np.exp(-s[k].numpy() @ basis.T)) for k in ("rc", "zc")]
        th = a+s["phi"].numpy()[:, None]
        return "bc", "Fourier", ring(th.ravel(), r.clip(.02,.98).ravel(), z.ravel()), np.linalg.pinv(basis)
    if "r" in p:
        xyz = ring(*(p[k].numpy() for k in ("th", "r", "z")))
        return "base" if "base" in p else "bias", "cylinder", xyz, None
    if "f.2.bias" in p:
        return "f.2.bias", "learned angles", ring(p["th"].numpy()), None
    key = "bias" if "curves" in p else "l1.bias"
    return key, "synthetic ring", ring(np.arange(len(p[key]))*2*np.pi/len(p[key])), None


class Part:
    def __init__(self, record, *, gain=.05, **settings):
        if not 0 <= gain <= .05:
            raise ValueError("gain outside [0,.05]")
        self.gain = gain
        raw = (ROOT/record["weights"]).read_bytes()
        digest = sha256(raw).hexdigest()
        if digest != record.get("sha256", digest):
            raise ValueError("source changed")
        self.source = torch.load(io.BytesIO(raw), weights_only=True, map_location="cpu")
        self.key, self.geometry, self.xyz, self.project = layout(self.source)
        self.material = Material(self.xyz, **settings)
        self.identity = [VERSION, record["id"], digest, gain, self.material.step,
                         self.material.plastic, self.material.space, self.material.time]

    def weights(self, bypass=False):
        """Frozen checkpoint format. Treat shared unchanged tensors as read-only."""
        p = self.source.copy()
        q = p
        d = self.material.bend
        if self.project is not None:
            q = p["state"] = p["state"].copy()
            d = d.reshape(-1, self.project.shape[1]) @ self.project.T
        base = q[self.key]
        q[self.key] = base.clone() if bypass else base + torch.as_tensor(self.gain*d, dtype=base.dtype)
        return p

    def save(self):
        return dict(identity=self.identity.copy(), material=self.material.save())

    def restore(self, saved):
        if saved["identity"] != self.identity:
            raise ValueError("different part or material")
        self.material.restore(saved["material"])


def load(name, **settings):
    index = json.loads((HERE/"index.json").read_bytes())
    if index["version"] != VERSION:
        raise ValueError("rebuild shelf")
    return Part(dict(index["parts"][name], id=name), **settings)

