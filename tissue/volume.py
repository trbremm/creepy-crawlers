"""The shared-rule volume of ca/spatial.py (class Layers), generalised for images (tissue/PLAN.md, stage 1):
RGB (or any cin) input, any image size, reflection padding at the image edges, several output channels.

A volume: the image plane is shared (one rule everywhere); along depth there are D layers, each linked only to itself
and the layers just above and below (3x3 kernels). Every layer sees the image at its own pixel and feeds the read-out.
Also PlainCNN, a control with (nearly) the same number of weights."""
import torch, torch.nn as nn, torch.nn.functional as Fn


class Volume(nn.Module):
    """Parameters per layer d: down (from d-1), self_, up (from d+1) 3x3 kernels; bias b; input weights win (cin per
    layer); read-out wo (cout x D) + bo (cout).  Input (B, cin, H, W) in [0, 1]; output (B, cout, H, W), linear.
    `fast=True` runs the same maths as ONE ordinary convolution with a banded (D, D, 3, 3) weight built from
    down/self_/up, instead of three grouped convolutions (identical output up to rounding; see the note in the report)."""
    def __init__(self, D=16, T=12, cin=3, cout=6, seed=0, fast=False):
        super().__init__(); g = torch.Generator().manual_seed(seed)
        r = lambda *s, sc=0.3: nn.Parameter(torch.randn(*s, generator=g) * sc)
        self.down, self.self_, self.up = r(D, 3, 3), r(D, 3, 3), r(D, 3, 3)
        self.b, self.win, self.wo = r(D, sc=0.1), r(D, cin, sc=1.0), r(cout, D)
        self.bo = nn.Parameter(torch.zeros(cout)); self.register_buffer('mask', torch.ones(D))
        self.T, self.fast = T, fast

    @property
    def D(self): return self.b.shape[0]

    def nparams(self): return sum(p.numel() for p in self.parameters())

    def banded(self):
        """The three link kernels as one (D_out, D_in, 3, 3) weight: self_ on the diagonal, down just below, up just above."""
        e = lambda k, off: torch.diag_embed(k.permute(1, 2, 0), offset=off).permute(2, 3, 0, 1)
        return e(self.self_, 0) + e(self.down[1:], -1) + e(self.up[:-1], 1)

    def forward(self, s, T=None, return_x=False):
        T = self.T if T is None else T
        B, _, H, W = s.shape; D = self.D; x = s.new_zeros(B, D, H, W); m = self.mask.view(1, D, 1, 1)
        drive = Fn.conv2d(2 * s - 1, self.win[:, :, None, None], self.b)            # each layer sees its own pixel only
        if self.fast: k_all = self.banded()
        else: k_self, k_down, k_up = self.self_[:, None], self.down[:, None], self.up[:, None]
        for _ in range(T):
            xp = Fn.pad(x, (1, 1, 1, 1), mode='reflect')
            if self.fast: pre = Fn.conv2d(xp, k_all)
            else:
                pre = Fn.conv2d(xp, k_self, groups=D)
                below = torch.cat([torch.zeros_like(xp[:, :1]), xp[:, :-1]], 1)   # layer d-1 seen by layer d
                above = torch.cat([xp[:, 1:], torch.zeros_like(xp[:, :1])], 1)    # layer d+1 seen by layer d
                pre = pre + Fn.conv2d(below, k_down, groups=D) + Fn.conv2d(above, k_up, groups=D)
            x = torch.tanh(pre + drive) * m
        out = Fn.conv2d(x, self.wo[:, :, None, None], self.bo)
        return (out, x) if return_x else out


class PlainCNN(nn.Module):
    """Control: `depth` layers of 3x3 conv + tanh (reflection padding), then a 1x1 output. The channel width is chosen
    so that the number of weights is as close as possible to target_params. Same input/output convention as Volume.
    Note its field of view is only (2*depth+1) pixels wide; a Volume with T settles sees (2*T+1)."""
    def __init__(self, target_params, depth, cin=3, cout=6, seed=0):
        super().__init__()
        count = lambda w: (cin * 9 * w + w) + (depth - 1) * (w * w * 9 + w) + (w * cout + cout)
        self.width = w = min(range(1, 1025), key=lambda w: abs(count(w) - target_params))
        self.depth, self.target_params = depth, target_params
        self.convs = nn.ModuleList([nn.Conv2d(cin if i == 0 else w, w, 3) for i in range(depth)])
        self.out = nn.Conv2d(w, cout, 1)
        g = torch.Generator().manual_seed(seed)
        with torch.no_grad():
            for c in list(self.convs) + [self.out]:   # PyTorch's default scale (uniform, 1/sqrt(fan_in)), from a seeded generator
                bound = (c.in_channels * c.kernel_size[0] * c.kernel_size[1]) ** -0.5
                c.weight.copy_((torch.rand(c.weight.shape, generator=g) * 2 - 1) * bound)
                c.bias.copy_((torch.rand(c.bias.shape, generator=g) * 2 - 1) * bound)
        assert self.nparams() == count(w)

    def nparams(self): return sum(p.numel() for p in self.parameters())

    def forward(self, s, T=None, return_x=False):   # T is accepted and ignored, so both models are called the same way
        x = 2 * s - 1
        for c in self.convs: x = torch.tanh(c(Fn.pad(x, (1, 1, 1, 1), mode='reflect')))
        out = self.out(x)
        return (out, x) if return_x else out
