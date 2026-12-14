"""Frozen external meadow fields -> block 13. Run with the dish Python."""
import json
import sys
from pathlib import Path

import torch
from ring import Ring, LAYER, rotate

DECIDE = Path(__file__).resolve().parents[2] / "decide"
sys.path.insert(0, str(DECIDE))
from attention_gates import Attn, SEEDS

PROMPTS = ["The dog decided to", "The horse wanted to",
           "The children stopped to", "The traveler chose to"]
DONORS = ["The frightened rabbit decided to", "The exhausted rabbit decided to"]


@torch.inference_mode()
def replay():
    dish = Ring(cpu=True)
    net, tok = dish.net, dish.tok
    tokens = [tok.encode(w, add_special_tokens=False) for w in (" run", " rest")]
    assert all(len(t) == 1 for t in tokens)
    run, rest = (t[0] for t in tokens)
    layer = net.model.layers[LAYER]
    gates = []
    for seed in SEEDS:
        gate = Attn(False)
        path = DECIDE / "results" / "attention_gates" / f"seed{seed}.pt"
        gate.load_state_dict(torch.load(path, map_location="cpu", weights_only=True)["attention"])
        gates.append(gate.eval().requires_grad_(False))

    def forward(texts, hidden=False):
        batch = tok(texts, padding=True, return_tensors="pt")
        pos = (batch.attention_mask.cumsum(-1) - 1).clamp_min(0)
        return net(**batch, position_ids=pos, use_cache=False,
                   output_hidden_states=hidden, logits_to_keep=1)

    a, b = forward(DONORS, True).hidden_states[LAYER][:, -1]
    direction = a - b
    axes = torch.stack([direction, -direction, rotate(direction, 90)])
    fields = torch.tensor([[.2, .9, fear, 0.] for fear in (0., 1.)])
    outputs = []

    def inject(module, args):
        x = args[0].clone()
        y = torch.stack([gate(fields) for gate in gates])
        outputs.append(y.tolist())
        delta = (y[..., 0] - y[..., 1])[:, None, :, None] * axes[None, :, None, :]
        x[:, -1] += delta.flatten(0, 2).repeat_interleave(len(PROMPTS), dim=0)
        return (x,) + args[1:]

    texts = PROMPTS * (len(gates) * len(axes) * len(fields))
    base = forward(texts).logits[:, -1]
    handle = layer.register_forward_pre_hook(inject)
    try:
        changed = forward(texts).logits[:, -1]
    finally:
        handle.remove()
    assert torch.equal(base, forward(texts).logits[:, -1])
    odds = (changed[:, run] - changed[:, rest]).reshape(len(gates), 3, 2, -1)
    shifts = odds[:, :, 1] - odds[:, :, 0]
    return dict(prompts=PROMPTS, donors=DONORS, seeds=SEEDS, fields=fields.tolist(),
                flee_rest=outputs[0], axes=["direct", "swapped", "orthogonal"],
                bypass=(base[:, run]-base[:, rest])[:len(PROMPTS)].tolist(),
                restored=True, log_odds=odds.tolist(), high_minus_low=shifts.tolist(),
                top_tokens=[tok.decode([i]) for i in changed.argmax(-1).tolist()],
                bypass_top=[tok.decode([i]) for i in base[:len(PROMPTS)].argmax(-1).tolist()])


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
