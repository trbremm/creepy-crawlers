"""One batch of four frozen contexts. Only residual differences cross the seams."""
from pathlib import Path
import torch

HOME = Path(__file__).resolve().parent
FILES = HOME / ".venv" / "models"
LAYER = 12


def rotate(x, angle):
    a, b = x.reshape(-1, 2).unbind(-1)
    return torch.stack({0: (a, b), 90: (-b, a), 180: (-a, -b),
                        270: (b, -a)}[angle], -1).flatten()


class Ring:
    def __init__(self, cpu=False):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_num_threads(3)
        self.device = "cuda" if torch.cuda.is_available() and not cpu else "cpu"
        self.tok = AutoTokenizer.from_pretrained(FILES / "smol", local_files_only=True)
        self.tok.pad_token = self.tok.eos_token
        self.tok.padding_side = "left"
        self.net = AutoModelForCausalLM.from_pretrained(
            FILES / "smol", local_files_only=True, attn_implementation="eager",
            torch_dtype=torch.float32).eval().requires_grad_(False).to(self.device)

    def forward(self, injection=None):
        def inject(module, args):
            x = args[0].clone()
            x[:4, -1] += injection
            return (x,) + args[1:]
        h = None
        if injection is not None:
            h = self.net.model.layers[LAYER].register_forward_pre_hook(inject)
        try:
            out = self.net(**self.inputs, position_ids=self.pos, use_cache=False,
                           output_hidden_states=True, logits_to_keep=1)
        finally:
            if h is not None:
                h.remove()
        return (out.hidden_states[LAYER][:, -1].clone(),
                out.hidden_states[LAYER + 1][:4, -1].clone(), out.logits[:, -1])

    @torch.inference_mode()
    def reset(self, contexts, pulse):
        if len(contexts) != 4 or any(not isinstance(s, str) or not s.strip() or
                                     len(s) > 160 for s in [*contexts, pulse]):
            raise ValueError("Supply four contexts and a pulse, each 1 to 160 characters.")
        data = self.tok([*contexts, pulse], padding=True, return_tensors="pt")
        if data.input_ids.shape[1] > 80:
            raise ValueError("Use shorter prompts (80 tokens maximum).")
        self.inputs = data.to(self.device)
        self.pos = (self.inputs.attention_mask.cumsum(-1) - 1).clamp_min(0)
        before, self.base, scores = self.forward()
        self.kick = before[4] - before[0]
        self.rest = scores
        self.delta = torch.zeros_like(self.base)
        self.tick = 0
        return self.view(scores)

    @torch.inference_mode()
    def step(self, wires, gain, fire=False):
        if len(wires) != 4 or any(a not in (0, 90, 180, 270, None) for a in wires):
            raise ValueError("Invalid seam")
        if not 0 <= gain <= 1.25:
            raise ValueError("Invalid gain")
        incoming = torch.zeros_like(self.delta)
        for i, angle in enumerate(wires):
            if angle is not None:
                incoming[(i + 1) % 4] = gain * rotate(self.delta[i], angle)
        if fire:
            incoming[0] += self.kick
        _, state, scores = self.forward(incoming)
        delta = state - self.base
        if not delta.isfinite().all() or delta.norm() > 100 * self.base.norm():
            raise ValueError("Signal exceeded the display range. Reset or reduce gain.")
        self.delta = delta
        self.tick += 1
        return self.view(scores)

    def view(self, scores):
        def top(row):
            p, ids = row.softmax(-1).topk(3)
            return [[self.tok.decode([i]), round(v * 100, 2)]
                    for i, v in zip(ids.tolist(), p.tolist())]
        return dict(tick=self.tick, device=self.device, pulse=top(self.rest[4]),
                    cells=[dict(top=top(scores[i]), rest=top(self.rest[i]),
                                values=self.delta[i].tolist(),
                                rms=self.delta[i].square().mean().sqrt().item())
                           for i in range(4)])
